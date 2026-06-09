from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import Flight
from datetime import datetime


class FlightRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all(self) -> list[Flight]:
        result = await self.db.execute(select(Flight))
        return result.scalars().all()

    async def get_by_id(self, flight_id: int) -> Flight | None:
        result = await self.db.execute(select(Flight).where(Flight.id == flight_id))
        return result.scalar_one_or_none()

    async def search(self, origin: str = "", destination: str = "", date: str = "") -> list[Flight]:
        query = select(Flight)
        if origin:
            query = query.where(Flight.origin.ilike(f"%{origin}%"))
        if destination:
            query = query.where(Flight.destination.ilike(f"%{destination}%"))
        if date:
            try:
                d = datetime.strptime(date, "%Y-%m-%d")
                query = query.where(Flight.departure_time >= d).where(
                    Flight.departure_time < d.replace(hour=23, minute=59))
            except ValueError:
                pass
        result = await self.db.execute(query)
        return result.scalars().all()

    async def create(self, flight: Flight) -> Flight:
        self.db.add(flight)
        await self.db.commit()
        await self.db.refresh(flight)
        return flight