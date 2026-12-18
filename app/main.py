from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from zoneinfo import ZoneInfo
from dotenv import load_dotenv
from os import getenv
from app.router import main_router
from app.startup_functions import all_startup_functions

load_dotenv()
ORIGINS = [getenv("ORIGINS")]

scheduler = AsyncIOScheduler(timezone=ZoneInfo("Europe/Paris"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Avant de lancer l'application :
    await all_startup_functions(app)
    # Charge les données des fichiers csv le premier de chaque mois à 3h du matin
    scheduler.add_job(
        all_startup_functions,
        args=[app],
        trigger="cron",
        day=1,
        hour=3,
        minute=00,
        id="monthly_csv_refresh",
    )
    scheduler.start()
    yield
    # Avant de fermer l'application :
    scheduler.shutdown()


app = FastAPI(lifespan=lifespan)

app.add_middleware(CORSMiddleware, allow_origins=ORIGINS, allow_methods=["GET", "POST"])

# inclusion du router principal
app.include_router(main_router)
