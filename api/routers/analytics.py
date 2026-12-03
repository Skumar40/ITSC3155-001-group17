from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..controllers.analytics import sales
from ..dependencies.database import get_db

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/sales")
def sales_report(db: Session = Depends(get_db)):
    return sales(db)
