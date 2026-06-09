from fastapi import APIRouter, Depends, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models import Ticket, Flight, Passenger, User

router = APIRouter(prefix="/tickets", tags=["tickets"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/")
async def my_tickets(request: Request, db: AsyncSession = Depends(get_db)):
    user_id = request.session.get("user_id")
    user = None
    tickets = []

    if user_id:
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

    if user:
        result = await db.execute(
            select(Ticket, Flight, Passenger)
            .join(Flight, Ticket.flight_id == Flight.id)
            .join(Passenger, Ticket.passenger_id == Passenger.id)
            .where(Passenger.email == user.email)
        )
        tickets = result.all()

    return templates.TemplateResponse(
        request=request,
        name="tickets/list.html",
        context={"tickets": tickets, "user": user}
    )