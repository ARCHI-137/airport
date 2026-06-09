from fastapi import APIRouter, Depends, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.repositories.flight_repository import FlightRepository
from app.models import Flight, Passenger, Ticket, User
from app.logger import setup_logger

logger = setup_logger("airport.flights")
router = APIRouter(prefix="/flights", tags=["flights"])
templates = Jinja2Templates(directory="app/templates")


async def get_current_user(request: Request, db: AsyncSession) -> User | None:
    user_id = request.session.get("user_id")
    if not user_id:
        return None
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


@router.get("/")
async def list_flights(
    request: Request,
    origin: str = "",
    destination: str = "",
    date: str = "",
    db: AsyncSession = Depends(get_db)
):
    repo = FlightRepository(db)
    flights = await repo.search(origin=origin, destination=destination, date=date)
    logger.info(f"Поиск рейсов: откуда='{origin}' куда='{destination}' дата='{date}' найдено={len(flights)}")
    return templates.TemplateResponse(
        request=request,
        name="flights/list.html",
        context={"flights": flights, "origin": origin, "destination": destination, "date": date}
    )


@router.get("/{flight_id}")
async def flight_detail(request: Request, flight_id: int, db: AsyncSession = Depends(get_db)):
    repo = FlightRepository(db)
    flight = await repo.get_by_id(flight_id)
    if not flight:
        logger.warning(f"Рейс не найден: id={flight_id}")
        return RedirectResponse("/flights")
    user = await get_current_user(request, db)
    logger.info(f"Просмотр рейса: {flight.flight_number} ({flight.origin} -> {flight.destination})")
    return templates.TemplateResponse(
        request=request,
        name="flights/detail.html",
        context={"flight": flight, "user": user}
    )


@router.post("/{flight_id}/buy")
async def buy_ticket(
    request: Request,
    flight_id: int,
    passport_number: str = Form(...),
    db: AsyncSession = Depends(get_db)
):
    user = await get_current_user(request, db)
    if not user:
        return RedirectResponse("/auth/login", status_code=303)

    repo = FlightRepository(db)
    flight = await repo.get_by_id(flight_id)

    if not flight or flight.seats_available <= 0:
        logger.warning(f"Попытка купить билет на недоступный рейс: id={flight_id}")
        return RedirectResponse(f"/flights/{flight_id}", status_code=303)

    result = await db.execute(select(Passenger).where(Passenger.email == user.email))
    passenger = result.scalar_one_or_none()
    if not passenger:
        passenger = Passenger(
            first_name=user.first_name,
            last_name=user.last_name,
            email=user.email,
            passport_number=passport_number
        )
        db.add(passenger)
        await db.flush()

    ticket = Ticket(flight_id=flight.id, passenger_id=passenger.id, is_paid=True)
    db.add(ticket)
    flight.seats_available -= 1
    await db.commit()

    logger.info(f"Куплен билет на рейс {flight.flight_number} пассажиром {user.email}")
    return RedirectResponse(f"/tickets?email={user.email}", status_code=303)