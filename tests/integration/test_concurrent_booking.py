import asyncio

import pytest
from sqlalchemy import select, text

from src.models import Booking, Room
from tests.helpers import stay


async def wait_for_both_requests(db):
    """Дожидаемся двух заблокированных транзакций до снятия блокировки."""
    waiting = text("""
        SELECT count(*) FROM pg_stat_activity
        WHERE datname = current_database()
          AND wait_event_type = 'Lock'
          AND state = 'active'
    """)
    async with asyncio.timeout(5):
        while await db.scalar(waiting) < 2:
            await asyncio.sleep(0.01)
            await db.execute(text('SELECT pg_stat_clear_snapshot()'))


@pytest.mark.anyio
async def test_two_guests_cannot_book_same_room(
    client, db, room, guest, other_guest
):
    data = {'room_id': room.id, **stay()}

    async with asyncio.TaskGroup() as tasks:
        async with db.begin():
            # Удерживаем номер, пока оба запроса не встанут в очередь.
            await db.execute(
                select(Room).filter_by(id=room.id).with_for_update()
            )
            requests = [
                tasks.create_task(
                    client.post('/bookings', headers=headers, json=data)
                )
                for headers in (guest, other_guest)
            ]
            await wait_for_both_requests(db)

    responses = sorted(
        (task.result() for task in requests), key=lambda r: r.status_code
    )
    assert [r.status_code for r in responses] == [201, 409]
    saved = (await db.scalars(select(Booking))).one()
    assert saved.user_id == responses[0].json()['user_id']
    assert saved.room_id == room.id
    assert saved.status == 'pending'
