from sqlalchemy import Column, Integer, String, DateTime,ForeignKey
from sqlalchemy.sql import func
from sqlalchemy import Column, Integer, Date, Time, String, ForeignKey
from app.database import Base


class Slot(Base):
    __tablename__ = "slots"
    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    center_id = Column(
        Integer,
        ForeignKey("procurement_centers.id"),
        nullable=False,
        index=True
    )

    slot_date = Column(
        Date,
        nullable=False
    )

    start_time = Column(
        Time,
        nullable=False
    )

    end_time = Column(
        Time,
        nullable=False
    )

    capacity = Column(
        Integer,
        nullable=False
    )

    booked_count = Column(
        Integer,
        nullable=False,
        default=0
    )

    status = Column(
        String(20),
        nullable=False,
        default="AVAILABLE"
    )


