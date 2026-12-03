from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..controllers import sandwiches as controller
from ..dependencies.database import get_db
from ..schemas import sandwiches as schema

router = APIRouter(prefix="/sandwiches", tags=["Sandwiches"])


@router.post("/", response_model=schema.Sandwich, status_code=201)
def create(request: schema.SandwichCreate, db: Session = Depends(get_db)):
    return controller.create(db, request)


@router.get("/", response_model=list[schema.Sandwich])
def read_all(category: str | None = None, db: Session = Depends(get_db)):
    return controller.read_all(db, category)


@router.get("/{item_id}", response_model=schema.Sandwich)
def read_one(item_id: int, db: Session = Depends(get_db)):
    return controller.read_one(db, item_id)


@router.put("/{item_id}", response_model=schema.Sandwich)
def update(item_id: int, request: schema.SandwichUpdate, db: Session = Depends(get_db)):
    return controller.update(db, item_id, request)


@router.delete("/{item_id}", status_code=204)
def delete(item_id: int, db: Session = Depends(get_db)):
    return controller.delete(db, item_id)
