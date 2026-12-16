from decimal import Decimal

import pytest
from sqlalchemy import select

from src.models import Booking
from tests.helpers import stay

pytestmark = pytest.mark.anyio


async def test_create_uses_owner_and_price_from_database(
    client, guest, user, room, db
):
    response = await client.post(
        '/bookings', headers=guest, json={'room_id': room.id, **stay(0, 3)}
    )
    assert response.status_code == 201
    data = response.json()
    saved = await db.get(Booking, data['id'])
    assert saved is not None
    assert saved.user_id == user.id
    assert saved.room_id == room.id
    assert saved.status == 'pending'
    assert saved.price_per_night == room.price_per_night
    assert Decimal(data['total_price']) == 3 * room.price_per_night


@pytest.mark.parametrize('start,end', [(-1, 2), (1, 1), (3, 2)])
async def test_invalid_stay_creates_nothing(
    client, guest, room, db, start, end
):
    response = await client.post(
        '/bookings',
        headers=guest,
        json={'room_id': room.id, **stay(start, end)},
    )
    assert response.status_code == 422
    assert await db.scalar(select(Booking.id)) is None


async def test_cannot_set_booking_owner_or_price(client, guest, room):
    response = await client.post(
        '/bookings',
        headers=guest,
        json={
            'room_id': room.id,
            **stay(),
            'user_id': 123,
            'status': 'confirmed',
            'price_per_night': 1,
        },
    )
    assert response.status_code == 422
    errors = response.json()['detail']
    assert {error['loc'][-1] for error in errors} == {
        'user_id',
        'status',
        'price_per_night',
    }


async def test_update_dates_keeps_original_rate(
    client, guest, admin, booking, room
):
    changed = await client.patch(
        f'/rooms/{room.id}', headers=admin, json={'price_per_night': 9999}
    )
    assert changed.status_code == 200
    url = f'/bookings/{booking["id"]}'
    response = await client.patch(url, headers=guest, json=stay(2, 6))
    assert response.status_code == 200
    details = await client.get(url, headers=guest)
    assert details.status_code == 200
    data = details.json()
    assert data['room_number'] == room.number
    assert data['hotel']['id'] == room.hotel_id
    assert data['booking'] == {
        **booking,
        **stay(2, 6),
        'total_price': str(room.price_per_night * 4),
    }


async def test_cannot_change_room_even_with_valid_dates(
    client, guest, booking
):
    response = await client.patch(
        f'/bookings/{booking["id"]}',
        headers=guest,
        json={**stay(2, 6), 'room_id': 999},
    )
    assert response.status_code == 422
    assert response.json()['detail'][0]['loc'] == ['body', 'room_id']


async def test_update_conflict_keeps_previous_dates(
    client, guest, booking, room, other_guest
):
    other = await client.post(
        '/bookings',
        headers=other_guest,
        json={'room_id': room.id, **stay(4, 7)},
    )
    assert other.status_code == 201
    url = f'/bookings/{booking["id"]}'
    response = await client.patch(url, headers=guest, json=stay(2, 5))
    assert response.status_code == 409
    assert (await client.get(url, headers=guest)).json()['booking'] == booking


async def test_confirmed_booking_cannot_be_edited_or_reconfirmed(
    client, guest, booking
):
    url = f'/bookings/{booking["id"]}'
    confirmed = await client.post(url + '/confirm', headers=guest)
    assert confirmed.status_code == 200
    assert confirmed.json()['status'] == 'confirmed'
    repeated = await client.post(url + '/confirm', headers=guest)
    assert repeated.status_code == 409
    changed = await client.patch(url, headers=guest, json=stay(6, 9))
    assert changed.status_code == 409


async def test_only_cancelled_booking_can_be_deleted(
    client, guest, booking, db
):
    url = f'/bookings/{booking["id"]}'
    assert (await client.delete(url, headers=guest)).status_code == 409
    cancelled = await client.post(url + '/cancel', headers=guest)
    assert cancelled.status_code == 200
    assert cancelled.json()['status'] == 'cancelled'
    assert (await client.delete(url, headers=guest)).status_code == 204
    assert await db.get(Booking, booking['id']) is None


async def test_other_user_cannot_see_or_cancel_booking(
    client, other_guest, booking, guest
):
    url = f'/bookings/{booking["id"]}'
    assert (await client.get('/bookings', headers=other_guest)).json() == []
    assert (await client.get(url, headers=other_guest)).status_code == 404
    cancel = await client.post(url + '/cancel', headers=other_guest)
    assert cancel.status_code == 404
    assert (await client.get('/bookings', headers=guest)).json() == [booking]


@pytest.mark.parametrize(
    'start,end,expected',
    [
        (0, 1, 201),
        (4, 6, 201),
        (0, 5, 409),
        (3, 5, 409),
    ],
)
async def test_booking_boundaries(
    client, booking, other_guest, start, end, expected
):
    response = await client.post(
        '/bookings',
        headers=other_guest,
        json={'room_id': booking['room_id'], **stay(start, end)},
    )
    assert response.status_code == expected


async def test_booking_requires_authentication(client, room, db):
    response = await client.post(
        '/bookings', json={'room_id': room.id, **stay()}
    )
    assert response.status_code == 401
    assert await db.scalar(select(Booking.id)) is None


async def test_confirmed_room_is_available_again_after_cancellation(
    client, guest, other_guest, booking
):
    url = f'/bookings/{booking["id"]}'
    data = {'room_id': booking['room_id'], **stay()}
    confirmed = await client.post(url + '/confirm', headers=guest)
    assert confirmed.status_code == 200
    conflict = await client.post('/bookings', headers=other_guest, json=data)
    assert conflict.status_code == 409
    cancelled = await client.post(url + '/cancel', headers=guest)
    assert cancelled.status_code == 200
    retry = await client.post('/bookings', headers=other_guest, json=data)
    assert retry.status_code == 201
    assert retry.json()['user_id'] != booking['user_id']
