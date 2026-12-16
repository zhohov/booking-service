import pytest

from tests.helpers import PASSWORD

pytestmark = pytest.mark.anyio


async def test_me_returns_only_public_fields(client, guest, user):
    response = await client.get('/users/me', headers=guest)
    assert response.status_code == 200
    assert response.json() == dict(
        id=user.id,
        email=user.email,
        first_name=user.first_name,
        last_name=user.last_name,
    )


async def test_me_requires_authentication(client):
    response = await client.get('/users/me')
    assert response.status_code == 401


async def test_password_change_replaces_credentials(client, guest, user):
    new = 'NewPassword123!'
    response = await client.patch(
        '/users/password',
        headers=guest,
        json={
            'current_password': PASSWORD,
            'new_password': new,
        },
    )
    assert response.status_code == 204
    for password, status in [(PASSWORD, 401), (new, 200)]:
        login = await client.post(
            '/auth/login',
            json={
                'email': user.email,
                'password': password,
            },
        )
        assert login.status_code == status


async def test_wrong_password_keeps_hash(client, guest, user, db):
    original = user.password_hash
    response = await client.patch(
        '/users/password',
        headers=guest,
        json={
            'current_password': 'incorrect',
            'new_password': 'NewPassword123!',
        },
    )
    assert response.status_code == 400
    await db.refresh(user)
    assert user.password_hash == original
