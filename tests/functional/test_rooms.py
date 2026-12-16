import pytest

from src.models import Room
from tests.helpers import stay

pytestmark = pytest.mark.anyio


async def test_admin_manages_room(client, admin, hotel):
    data = dict(hotel_id=hotel.id, number='102', price_per_night='1000.25')
    created = await client.post('/rooms', headers=admin, json=data)
    assert created.status_code == 201
    room_id = created.json()['id']
    url = f'/rooms/{room_id}'
    updated = await client.patch(url, headers=admin, json={'number': '103'})
    assert updated.status_code == 200
    details = await client.get(url)
    assert details.status_code == 200
    assert details.json() == {**data, 'id': room_id, 'number': '103'}

    assert (await client.delete(url, headers=admin)).status_code == 204
    assert (await client.get(url)).status_code == 404


async def test_duplicate_room_in_same_hotel(client, admin, room):
    data = dict(
        hotel_id=room.hotel_id, number=room.number, price_per_night=500
    )
    response = await client.post('/rooms', headers=admin, json=data)
    assert response.status_code == 409
    assert len((await client.get('/rooms')).json()) == 1


async def test_guest_cannot_change_price(client, guest, room):
    response = await client.patch(
        f'/rooms/{room.id}', headers=guest, json={'price_per_night': 10}
    )
    assert response.status_code == 403


async def test_cannot_delete_booked_room(client, admin, booking):
    response = await client.delete(
        f'/rooms/{booking["room_id"]}', headers=admin
    )
    assert response.status_code == 409


async def test_search_filters_before_pagination(
    client, db, city, room, booking
):
    cheap = Room(hotel_id=room.hotel_id, number='102', price_per_night=1000)
    free = Room(
        hotel_id=room.hotel_id,
        number='103',
        price_per_night=room.price_per_night,
    )
    expensive = Room(
        hotel_id=room.hotel_id, number='104', price_per_night=5000
    )
    db.add_all([cheap, free, expensive])
    await db.commit()
    params = dict(
        city_id=city.id,
        hotel_id=room.hotel_id,
        min_price='2400.50',
        max_price='2400.50',
        limit=1,
        **stay(2, 3),
    )
    response = await client.get('/rooms', params=params)
    assert response.status_code == 200
    assert [item['id'] for item in response.json()] == [free.id]
    assert (
        await client.get('/rooms', params={**params, 'offset': 1})
    ).json() == []


@pytest.mark.parametrize(
    'params',
    [
        {'check_in': '2030-01-01'},
        {'min_price': 2000, 'max_price': 1000},
    ],
)
async def test_invalid_search_range(client, params):
    response = await client.get('/rooms', params=params)
    assert response.status_code == 422


async def test_zero_price_rejected(client, room, admin):
    response = await client.patch(
        f'/rooms/{room.id}', headers=admin, json={'price_per_night': 0}
    )
    assert response.status_code == 422
    assert response.json()['detail'][0]['loc'] == ['body', 'price_per_night']
