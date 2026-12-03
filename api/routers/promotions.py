from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..controllers import promotions as controller
from ..dependencies.database import get_db
from ..schemas import promotions as schema

router = APIRouter(prefix="/promotions", tags=["Promotions"])


@router.post("/", response_model=schema.Promotion, status_code=201)
def create(request: schema.PromotionCreate, db: Session = Depends(get_db)):
    return controller.create(db, request)


@router.get("/", response_model=list[schema.Promotion])
def read_all(db: Session = Depends(get_db)):
    return controller.read_all(db)


@router.get("/validate/{code}", response_model=schema.Promotion)
def validate(code: str, db: Session = Depends(get_db)):
    return controller.validate_code(db, code)


@router.get("/{item_id}", response_model=schema.Promotion)
def read_one(item_id: int, db: Session = Depends(get_db)):
    return controller.read_one(db, item_id)


@router.put("/{item_id}", response_model=schema.Promotion)
def update(item_id: int, request: schema.PromotionUpdate, db: Session = Depends(get_db)):
    return controller.update(db, item_id, request)


@router.delete("/{item_id}", status_code=204)
def delete(item_id: int, db: Session = Depends(get_db)):
    return controller.delete(db, item_id)
