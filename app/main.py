from fastapi import FastAPI
from sqlalchemy import text

from app.database import engine,Base
from app.models.user import User
from app.models.procurement_center import ProcurementCenter
from app.models.slot import Slot
from app.models.bookings import Booking
from app.routers.slots import router as slots_router
from app.routers.bookings import router as bookings_router
from app.routers.auth import router as auth_router
from app.routers.procurement_centers import (
    router as procurement_centers_router
)

app=FastAPI()


Base.metadata.create_all(bind=engine)

app.include_router(auth_router)
app.include_router(slots_router)
app.include_router(bookings_router)
app.include_router(procurement_centers_router)

@app.get("/")
def home():
   return {"message":"Your Backend is Connected to MySQL ..."}


@app.get("/health")
def health_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected"
        }

    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e)
        }