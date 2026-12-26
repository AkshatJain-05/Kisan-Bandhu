from sqlalchemy import Column, Integer, String

from app.database import Base


class ProcurementCenter(Base):

    __tablename__ = "procurement_centers"

    id = Column(Integer, primary_key=True, index=True)

    district = Column(
        String(100),
        nullable=False,
        index=True
    )

    tehsil = Column(
        String(100),
        nullable=False
    )

    society_name = Column(
        String(255),
        nullable=False
    )

    center_number = Column(
        Integer,
        nullable=True
    )

    crop = Column(
        String(50),
        nullable=False,
        index=True
    )

    center_type = Column(
        String(50),
        nullable=False
    )

    center_location = Column(
        String(255),
        nullable=False
    )

    season_year = Column(
        String(20),
        nullable=True
    )

    data_source = Column(
        String(500),
        nullable=True
    )