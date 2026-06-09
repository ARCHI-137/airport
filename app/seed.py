import asyncio
from datetime import datetime
from app.database import AsyncSessionLocal
from app.models import Flight, Ticket, Passenger
from sqlalchemy import delete

async def seed():
    async with AsyncSessionLocal() as db:
        await db.execute(delete(Ticket))
        await db.execute(delete(Passenger))
        await db.execute(delete(Flight))
        await db.commit()
        flights = [
            Flight(
                flight_number="SU123",
                origin="Москва",
                destination="Санкт-Петербург",
                departure_time=datetime(2026, 6, 1, 10, 0),
                arrival_time=datetime(2026, 6, 1, 12, 30),
                price=10000,
                seats_total=180,
                seats_available=45,
            ),
            Flight(
                flight_number="BT456",
                origin="Москва",
                destination="Владивосток",
                departure_time=datetime(2026, 6, 2, 14, 0),
                arrival_time=datetime(2026, 6, 2, 15, 45),
                price=30000,
                seats_total=150,
                seats_available=12,
            ),
            Flight(
                flight_number="FR789",
                origin="Москва",
                destination="Самара",
                departure_time=datetime(2026, 6, 3, 8, 30),
                arrival_time=datetime(2026, 6, 3, 10, 0),
                price=25000,
                seats_total=200,
                seats_available=98,
            ),
        ]
        db.add_all(flights)
        await db.commit()
        print("Рейсы добавлены!")

if __name__ == "__main__":
    asyncio.run(seed())