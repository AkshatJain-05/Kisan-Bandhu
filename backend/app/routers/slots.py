from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, Depends,HTTPException
from sqlalchemy.orm import Session

from app.core.dependencies import (
    get_current_user,
    get_current_officer
    )
from app.database import get_db
from app.models.procurement_center import ProcurementCenter
from app.models.slot import Slot
from app.models.user import User
from app.schemas.slot import SlotCreate, SlotResponse


router = APIRouter(
    prefix="/slots",
    tags=["Slots"]
)


@router.post(
    "/",
    response_model=SlotResponse
)
def create_slot(
    request: SlotCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_officer)
):
    center = db.query(ProcurementCenter).filter(
        ProcurementCenter.id == request.center_id
    ).first()

    if not center:
        raise HTTPException(
            status_code=404,
            detail="Procurement center not found."
        )

    if datetime.combine(request.slot_date, request.start_time) <= datetime.now(timezone(timedelta(hours=5, minutes=30))).replace(tzinfo=None):
        raise HTTPException(400, "Enter a future slot in Indian time.")

    if request.start_time >= request.end_time:
        raise HTTPException(
            status_code=400,
            detail="Start time must be before end time."
        )

    slot = Slot(
        center_id=request.center_id,
        slot_date=request.slot_date,
        start_time=request.start_time,
        end_time=request.end_time,
        capacity=request.capacity,
        booked_count=0,
        status="AVAILABLE"
    )

    db.add(slot)
    db.commit()
    db.refresh(slot)

    return slot


@router.get(
    "/",
    response_model=list[SlotResponse]
)
def get_slots(
    center_id: int,
    slot_date: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Slot).filter(
        Slot.center_id == center_id
    )

    if slot_date:
        query = query.filter(
            Slot.slot_date == slot_date
        )

    slots = query.order_by(
        Slot.slot_date,
        Slot.start_time
    ).all()

    return slots