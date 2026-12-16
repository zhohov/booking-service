import pytest

from src.models import City, Hotel

pytestmark = pytest.mark.anyio


async def test_admin_creates_and_deletes_hotel(client, admin, city):
    data = dict(name='Волга', address='Мира, 1', city_id=city.id)
    created = await client.post('/hotels', headers=admin, json=data)
    assert created.status_code == 201
    url = f'/hotels/{created.json()["id"]}'
    details = await client.get(url)
    assert details.status_code == 200
    assert details.json() == {
        **data,
        'id': created.json()['id'],
        'description': None,
    }

    deleted = await client.delete(url, headers=admin)
    assert deleted.status_code == 204
    assert (await client.get(url)).status_code == 404


async def test_filter_by_city_before_pagination(client, db, city, hotel):
    other = City(name='Волгоград')
    db.add(other)
    await db.flush()
    db.add(Hotel(city_id=other.id, name='Волга', address='Мира, 1'))
    second = Hotel(city_id=city.id, name='Закат', address='Мира, 2')
    db.add(second)
    await db.commit()

    response = await client.get(
        '/hotels',
        params={
            'city_id': city.id,
            'limit': 1,
            'offset': 1,
        },
    )
    assert response.status_code == 200
    assert [item['id'] for item in response.json()] == [second.id]


async def test_patch_clears_description_and_keeps_address(
    client, admin, hotel, db
):
    response = await client.patch(
        f'/hotels/{hotel.id}',
        headers=admin,
        json={'name': '  Новый  ', 'description': None},
    )
    assert response.status_code == 200
    await db.refresh(hotel)
    assert hotel.name == 'Новый'
    assert hotel.description is None
    assert hotel.address == 'Мира, 1'


async def test_guest_cannot_delete_hotel(client, guest, hotel):
    url = f'/hotels/{hotel.id}'
    assert (await client.delete(url, headers=guest)).status_code == 403
    assert (await client.get(url)).status_code == 200


async def test_unknown_city(client, admin):
    data = dict(name='Волга', address='Мира, 1', city_id=999)
    response = await client.post('/hotels', headers=admin, json=data)
    assert response.status_code == 404
    assert (await client.get('/hotels')).json() == []


async def test_hotel_with_rooms_cannot_be_deleted(client, admin, room):
    response = await client.delete(f'/hotels/{room.hotel_id}', headers=admin)
    assert response.status_code == 409
    assert (await client.get(f'/rooms/{room.id}')).status_code == 200
