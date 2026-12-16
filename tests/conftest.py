import os
from decimal import Decimal

import pytest
from httpx import ASGITransport, AsyncClient
from pwdlib import PasswordHash

from src.infrastructure.auth import JWTService
from src.models import City, Hotel, Room, User
from tests.helpers import PASSWORD, stay


@pytest.fixture
def anyio_backend():
    return 'asyncio'


@pytest.fixture
async def db():
    """Очищаем тестовую БД между сценариями с независимыми транзакциями."""
    if not os.getenv('DB_URL'):
        pytest.fail('Запустите тестовое окружение через make test')

    from src.infrastructure.db.session import engine, session_factory

    if engine.url.host != 'test-db' or engine.url.database != 'booking_test':
        pytest.fail('Очистка разрешена только в тестовой БД')

    try:
        async with engine.begin() as conn:
            await conn.exec_driver_sql(
                'TRUNCATE bookings, rooms, hotels, cities, users'
            )
        async with session_factory() as session:
            yield session
    finally:
        await engine.dispose()


@pytest.fixture
async def client(db):
    from src.main import app

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url='http://test/api/v1'
    ) as client:
        yield client


@pytest.fixture(scope='session')
def password_hash():
    return PasswordHash.recommended().hash(PASSWORD)


@pytest.fixture
def account(db, password_hash):
    async def create(email, role='user'):
        user = User(
            email=email,
            role=role,
            first_name='Анна',
            last_name='Иванова',
            password_hash=password_hash,
        )
        db.add(user)
        await db.commit()
        return user

    return create


@pytest.fixture
async def user(account):
    return await account('user@example.com')


def auth_headers(user):
    tokens = JWTService(os.environ['JWT_SECRET'])
    return {'Authorization': f'Bearer {tokens.create_access_token(user.id)}'}


@pytest.fixture
def guest(user):
    return auth_headers(user)


@pytest.fixture
async def other_guest(account):
    return auth_headers(await account('other@example.com'))


@pytest.fixture
async def admin(account):
    return auth_headers(await account('admin@example.com', role='admin'))


@pytest.fixture
async def city(db):
    city = City(name='Москва')
    db.add(city)
    await db.commit()
    return city


@pytest.fixture
async def hotel(db, city):
    hotel = Hotel(
        city_id=city.id, name='Восход', address='Мира, 1', description='Центр'
    )
    db.add(hotel)
    await db.commit()
    return hotel


@pytest.fixture
async def room(db, hotel):
    room = Room(
        hotel_id=hotel.id, number='101', price_per_night=Decimal('2400.50')
    )
    db.add(room)
    await db.commit()
    return room


@pytest.fixture
async def booking(client, guest, room):
    response = await client.post(
        '/bookings', headers=guest, json={'room_id': room.id, **stay()}
    )
    assert response.status_code == 201, response.text
    return response.json()
