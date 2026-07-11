from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.hcp import HCP
from app.schemas.hcp import HCPRead

router = APIRouter(prefix="/hcps", tags=["HCPs"])


@router.get("", response_model=list[HCPRead])
def list_hcps(db: Session = Depends(get_db)):
    return db.query(HCP).order_by(HCP.name).all()
