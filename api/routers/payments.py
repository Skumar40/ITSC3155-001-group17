from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..controllers import crud
from ..dependencies.database import get_db
from ..models.payments import Payment
from ..schemas import payments as schema

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post("/", response_model=schema.Payment, status_code=201)
def create(request: schema.PaymentCreate, db: Session = Depends(get_db)):
    return crud.create(db, Payment, request)


@router.get("/", response_model=list[schema.Payment])
def read_all(db: Session = Depends(get_db)):
    return crud.read_all(db, Payment)


@router.get("/{item_id}", response_model=schema.Payment)
def read_one(item_id: int, db: Session = Depends(get_db)):
    return crud.read_one(db, Payment, item_id)


@router.put("/{item_id}", response_model=schema.Payment)
def update(item_id: int, request: schema.PaymentUpdate, db: Session = Depends(get_db)):
    return crud.update(db, Payment, item_id, request)


@router.delete("/{item_id}", status_code=204)
def delete(item_id: int, db: Session = Depends(get_db)):
    crud.delete(db, Payment, item_id)
