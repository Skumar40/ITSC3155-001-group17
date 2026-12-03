from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..controllers import crud
from ..dependencies.database import get_db
from ..models.reviews import Review
from ..schemas import reviews as schema

router = APIRouter(prefix="/reviews", tags=["Reviews"])


@router.post("/", response_model=schema.Review, status_code=201)
def create(request: schema.ReviewCreate, db: Session = Depends(get_db)):
    return crud.create(db, Review, request)


@router.get("/", response_model=list[schema.Review])
def read_all(db: Session = Depends(get_db)):
    return crud.read_all(db, Review)


@router.get("/{item_id}", response_model=schema.Review)
def read_one(item_id: int, db: Session = Depends(get_db)):
    return crud.read_one(db, Review, item_id)


@router.put("/{item_id}", response_model=schema.Review)
def update(item_id: int, request: schema.ReviewUpdate, db: Session = Depends(get_db)):
    return crud.update(db, Review, item_id, request)


@router.delete("/{item_id}", status_code=204)
def delete(item_id: int, db: Session = Depends(get_db)):
    crud.delete(db, Review, item_id)
