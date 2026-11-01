from pydantic import BaseModel,Field
from datetime import date,time


class SlotCreate(BaseModel):
    center_id: int
    slot_date: date
    start_time: time
    end_time: time
    capacity: int = Field(gt=0)


class SlotResponse(BaseModel):
    id: int
    center_id: int
    slot_date: date
    start_time: time
    end_time: time
    capacity: int
    booked_count: int
    status: str

    class Config:
        from_attributes = True