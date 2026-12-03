from sqlalchemy import func

from . import crud
from ..models.sandwiches import Sandwich


def create(db, request):
    return crud.create(db, Sandwich, request)


def read_all(db, category=None):
    query = db.query(Sandwich)
    if category is not None:
        query = query.filter(func.lower(Sandwich.category) == category.lower())
    return query.order_by(Sandwich.id).all()


def read_one(db, item_id):
    return crud.read_one(db, Sandwich, item_id)


def update(db, item_id, request):
    return crud.update(db, Sandwich, item_id, request)


def delete(db, item_id):
    return crud.delete(db, Sandwich, item_id)
