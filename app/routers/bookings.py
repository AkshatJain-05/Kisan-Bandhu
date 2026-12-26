from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.bookings import Booking
from app.models.slot import Slot
from app.models.user import User
from app.schemas.booking import BookingCreate, BookingResponse
from app.core.dependencies import get_current_farmer


router = APIRouter(
    prefix="/bookings",
    tags=["Bookings"]
)


@router.post(
    "/",
    response_model=BookingResponse
)
def create_booking(
    request: BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_farmer)
):
    # 1. Find the requested slot
    slot = db.query(Slot).filter(
        Slot.id == request.slot_id
    ).first()

    if not slot:
        raise HTTPException(
            status_code=404,
            detail="Slot not found."
        )

    # 2. Check whether the slot is open
    if slot.status != "AVAILABLE":
        raise HTTPException(
            status_code=400,
            detail="This slot is not available."
        )

    # 3. Check capacity
    if slot.booked_count >= slot.capacity:
        slot.status = "FULL"

        db.commit()

        raise HTTPException(
            status_code=400,
            detail="This slot is full."
        )

    # 4. Check for duplicate booking
    existing_booking = db.query(Booking).filter(
        Booking.farmer_id == current_user.id,
        Booking.slot_id == request.slot_id,
        Booking.status == "CONFIRMED"
    ).first()

    if existing_booking:
        raise HTTPException(
            status_code=400,
            detail="You have already booked this slot."
        )

    # 5. Create booking
    booking = Booking(
        farmer_id=current_user.id,
        slot_id=request.slot_id,
        status="CONFIRMED"
    )

    db.add(booking)

    # 6. Increase booked count
    slot.booked_count += 1

    # 7. If capacity is now reached, mark slot FULL
    if slot.booked_count >= slot.capacity:
        slot.status = "FULL"

    db.commit()
    db.refresh(booking)

    return booking


@router.get(
    "/my",
    response_model=list[BookingResponse]
)
def get_my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_farmer)
):
    bookings = db.query(Booking).filter(
        Booking.farmer_id == current_user.id
    ).order_by(
        Booking.created_at.desc()
    ).all()

    return bookings


@router.delete(
    "/{booking_id}",
    response_model=BookingResponse
)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_farmer)
):
    # 1. Find the booking
    booking = db.query(Booking).filter(
        Booking.id == booking_id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found."
        )

    # 2. Make sure this booking belongs to the logged-in farmer
    if booking.farmer_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You cannot cancel this booking."
        )

    # 3. Don't cancel an already cancelled booking
    if booking.status == "CANCELLED":
        raise HTTPException(
            status_code=400,
            detail="Booking is already cancelled."
        )

    # 4. Find the associated slot
    slot = db.query(Slot).filter(
        Slot.id == booking.slot_id
    ).first()

    # 5. Cancel booking
    booking.status = "CANCELLED"

    # 6. Free the slot capacity
    if slot and slot.booked_count > 0:
        slot.booked_count -= 1

        if slot.status == "FULL":
            slot.status = "AVAILABLE"

    db.commit()
    db.refresh(booking)

    return booking