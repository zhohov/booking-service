import pytest
from pwdlib import PasswordHash
from sqlalchemy import select

from src.models import User
from tests.helpers import PASSWORD

pytestmark = pytest.mark.anyio


@pytest.fixture
def registration():
    return dict(
        email='User@example.com',
        first_name='Иван',
        last_name='Петров',
        password=PASSWORD,
    )


@pytest.fixture
async def tokens(client, user):
    response = await client.post(
        '/auth/login',
        json={
            'email': user.email,
            'password': PASSWORD,
        },
    )
    assert response.status_code == 200, response.text
    return response.json()


async def test_register_persists_normalized_email_and_hash(
    client, db, registration
):
    response = await client.post('/auth/register', json=registration)
    assert response.status_code == 201
    user = (await db.scalars(select(User))).one()
    assert user.email == 'user@example.com'
    assert user.role == 'user'
    assert PasswordHash.recommended().verify(PASSWORD, user.password_hash)
    assert response.json() == dict(
        id=user.id, email=user.email, first_name='Иван', last_name='Петров'
    )


async def test_duplicate_email_does_not_replace_user(
    client, db, user, registration
):
    response = await client.post('/auth/register', json=registration)
    assert response.status_code == 409
    await db.refresh(user)
    assert user.first_name == 'Анна'


@pytest.mark.parametrize(
    'field,value', [('email', 'invalid'), ('password', 'short')]
)
async def test_invalid_registration(client, db, registration, field, value):
    registration[field] = value
    response = await client.post('/auth/register', json=registration)
    assert response.status_code == 422
    assert response.json()['detail'][0]['loc'] == ['body', field]
    assert await db.scalar(select(User.id)) is None


async def test_login_rejects_wrong_password(client, user):
    response = await client.post(
        '/auth/login',
        json={
            'email': user.email,
            'password': 'wrong-password',
        },
    )
    assert response.status_code == 401
    assert 'access_token' not in response.json()


async def test_refresh_issues_usable_access_token(client, tokens, user):
    response = await client.post(
        '/auth/refresh',
        json={
            'refresh_token': tokens['refresh_token'],
        },
    )
    assert response.status_code == 200
    access = response.json()['access_token']
    profile = await client.get(
        '/users/me', headers={'Authorization': f'Bearer {access}'}
    )
    assert profile.status_code == 200
    assert profile.json()['id'] == user.id


async def test_refresh_rejects_access_token(client, tokens):
    response = await client.post(
        '/auth/refresh',
        json={
            'refresh_token': tokens['access_token'],
        },
    )
    assert response.status_code == 401
    assert response.headers['www-authenticate'] == 'Bearer'


async def test_logout_accepts_refresh_token(client, tokens):
    response = await client.post(
        '/auth/logout',
        json={
            'refresh_token': tokens['refresh_token'],
        },
    )
    assert response.status_code == 204
    assert not response.content
