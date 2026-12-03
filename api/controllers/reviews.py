from . import crud
from ..models.reviews import Review


def create(db, request):
    return crud.create(db, Review, request)


def read_all(db):
    return crud.read_all(db, Review)


def read_one(db, item_id):
    return crud.read_one(db, Review, item_id)


def update(db, item_id, request):
    return crud.update(db, Review, item_id, request)


def delete(db, item_id):
    return crud.delete(db, Review, item_id)
