from datetime import datetime
from pydantic import BaseModel


class BookingCreate(BaseModel):
    slot_id: int


class BookingResponse(BaseModel):
    id: int
    farmer_id: int
    slot_id: int
    status: str
    created_at: datetime

    class Config:
        from_attributes = True