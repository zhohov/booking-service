import pytest

from tests.helpers import stay

pytestmark = pytest.mark.anyio


async def test_guest_cannot_access_admin_bookings(client, guest, booking):
    for path in ['/admin/bookings', f'/admin/bookings/{booking["id"]}']:
        response = await client.get(path, headers=guest)
        assert response.status_code == 403


async def test_admin_filters_bookings_by_owner_and_hotel(
    client, admin, user, room, booking, other_guest
):
    second = await client.post(
        '/bookings',
        headers=other_guest,
        json={'room_id': room.id, **stay(5, 7)},
    )
    assert second.status_code == 201
    path = '/admin/bookings'
    response = await client.get(path, headers=admin)
    assert response.status_code == 200
    assert response.json() == [second.json(), booking]
    filtered = await client.get(
        path,
        headers=admin,
        params={'hotel_id': room.hotel_id, 'user_id': user.id},
    )
    assert filtered.json() == [booking]
    empty = await client.get(
        path, headers=admin, params={'hotel_id': room.hotel_id + 1}
    )
    assert empty.json() == []


async def test_admin_sees_guest_without_credentials(
    client, admin, booking, user
):
    response = await client.get(
        f'/admin/bookings/{booking["id"]}', headers=admin
    )
    assert response.status_code == 200
    data = response.json()
    assert data['booking'] == booking
    assert data['guest'] == dict(
        id=user.id,
        email=user.email,
        first_name=user.first_name,
        last_name=user.last_name,
    )
