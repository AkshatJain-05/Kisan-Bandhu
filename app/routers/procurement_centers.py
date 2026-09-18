from fastapi import APIRouter, Depends,HTTPException
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database import get_db
from app.models.procurement_center import ProcurementCenter
from app.schemas.procurement_center import ProcurementCenterResponse


router = APIRouter(
    prefix="/centers",
    tags=["Procurement Centers"]
)


@router.get("/", response_model=list[ProcurementCenterResponse])
def get_procurement_centers(
    district: str,
    crop: str,
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)
):

    centers = db.query(
        ProcurementCenter
    ).filter(

        ProcurementCenter.district.ilike(district),

        ProcurementCenter.crop.ilike(crop)

    ).all()

    if (centers):
        return centers
    else:
        raise HTTPException(
                    status_code=404,
                    detail="Centers of your preference are not available..."
                )