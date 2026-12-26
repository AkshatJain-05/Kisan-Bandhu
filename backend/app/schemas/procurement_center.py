from pydantic import BaseModel
from typing import Optional


class ProcurementCenterResponse(BaseModel):

    id: int

    district: str

    tehsil: str

    society_name: str

    center_number: Optional[int] = None

    crop: str

    center_type: str

    center_location: str

    season_year: Optional[str] = None


    class Config:
        from_attributes = True