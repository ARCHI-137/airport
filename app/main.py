from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from starlette.middleware.sessions import SessionMiddleware
from app.routers import flights, tickets, auth
from app.logger import setup_logger
from dotenv import load_dotenv
import os
import time

load_dotenv()
logger = setup_logger("airport.main")

app = FastAPI(title="Airport")
app.add_middleware(SessionMiddleware, secret_key=os.getenv("SECRET_KEY", "fallback-secret"))
app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.include_router(flights.router)
app.include_router(tickets.router)
app.include_router(auth.router)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = round((time.time() - start) * 1000, 2)
    logger.info(f"{request.method} {request.url.path} -> {response.status_code} ({duration}ms)")
    return response


@app.get("/")
async def root():
    return RedirectResponse("/flights")