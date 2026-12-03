from datetime import date

from fastapi import HTTPException

from . import crud
from ..models.promotions import Promotion


def create(db, request):
    return crud.create(db, Promotion, request)


def read_all(db):
    return crud.read_all(db, Promotion)


def read_one(db, item_id):
    return crud.read_one(db, Promotion, item_id)


def update(db, item_id, request):
    return crud.update(db, Promotion, item_id, request)


def delete(db, item_id):
    return crud.delete(db, Promotion, item_id)


def validate_promotion(promotion):
    if promotion.expiration_date and promotion.expiration_date < date.today():
        raise HTTPException(status_code=400, detail="Promotion has expired.")
    return promotion


def validate_code(db, code):
    promotion = db.query(Promotion).filter(Promotion.code == code).first()
    if promotion is None:
        raise HTTPException(status_code=404, detail="Promotion not found.")
    return validate_promotion(promotion)
