from fastapi import APIRouter, Depends, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import bcrypt
from app.database import get_db
from app.models import User
from app.logger import setup_logger

logger = setup_logger("airport.auth")
router = APIRouter(prefix="/auth", tags=["auth"])
templates = Jinja2Templates(directory="app/templates")


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())


@router.get("/register")
async def register_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="auth/register.html",
        context={}
    )


@router.post("/register")
async def register(
    request: Request,
    first_name: str = Form(...),
    last_name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(User).where(User.email == email))
    existing = result.scalar_one_or_none()
    if existing:
        logger.warning(f"Попытка регистрации с существующим email: {email}")
        return templates.TemplateResponse(
            request=request,
            name="auth/register.html",
            context={"error": "Пользователь с таким email уже существует"}
        )

    user = User(
        email=email,
        hashed_password=hash_password(password),
        first_name=first_name,
        last_name=last_name
    )
    db.add(user)
    await db.commit()

    logger.info(f"Новый пользователь зарегистрирован: {email}")
    request.session["user_id"] = user.id
    request.session["user_name"] = user.first_name
    return RedirectResponse("/flights", status_code=303)


@router.get("/login")
async def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="auth/login.html",
        context={}
    )


@router.post("/login")
async def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if not user or not verify_password(password, user.hashed_password):
        logger.warning(f"Неудачная попытка входа: {email}")
        return templates.TemplateResponse(
            request=request,
            name="auth/login.html",
            context={"error": "Неверный email или пароль"}
        )

    logger.info(f"Пользователь вошёл: {email}")
    request.session["user_id"] = user.id
    request.session["user_name"] = user.first_name
    return RedirectResponse("/flights", status_code=303)


@router.get("/logout")
async def logout(request: Request):
    logger.info(f"Пользователь вышел, session: {dict(request.session)}")
    request.session.clear()
    return RedirectResponse("/flights", status_code=303)