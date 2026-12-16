import pytest
from httpx import AsyncClient

from tests.helpers import PASSWORD, stay


@pytest.mark.anyio
async def test_booking_flow(room):
    """Регистрация, поиск, бронирование и отмена через запущенный API."""
    async with AsyncClient(base_url='http://api:8000/api/v1') as client:
        credentials = {'email': 'traveller@example.com', 'password': PASSWORD}
        registration = await client.post(
            '/auth/register',
            json={
                **credentials,
                'first_name': 'Пётр',
                'last_name': 'Иванов',
            },
        )
        assert registration.status_code == 201
        login = await client.post('/auth/login', json=credentials)
        assert login.status_code == 200
        access = login.json()['access_token']
        client.headers['Authorization'] = f'Bearer {access}'

        dates = stay()
        available = await client.get('/rooms', params=dates)
        assert available.status_code == 200
        assert [r['id'] for r in available.json()] == [room.id]

        created = await client.post(
            '/bookings',
            json={
                'room_id': room.id,
                **dates,
            },
        )
        assert created.status_code == 201
        booking = created.json()
        assert booking['user_id'] == registration.json()['id']
        assert booking['status'] == 'pending'
        assert (await client.get('/rooms', params=dates)).json() == []

        url = f'/bookings/{booking["id"]}'
        confirmed = await client.post(url + '/confirm')
        assert confirmed.status_code == 200
        assert confirmed.json()['status'] == 'confirmed'
        assert (await client.get('/bookings')).json() == [confirmed.json()]
        assert (await client.get('/rooms', params=dates)).json() == []

        cancelled = await client.post(url + '/cancel')
        assert cancelled.status_code == 200
        assert cancelled.json()['status'] == 'cancelled'
        assert (
            await client.get('/rooms', params=dates)
        ).json() == available.json()
