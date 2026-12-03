from . import crud
from ..models.payments import Payment


def create(db, request):
    return crud.create(db, Payment, request)


def read_all(db):
    return crud.read_all(db, Payment)


def read_one(db, item_id):
    return crud.read_one(db, Payment, item_id)


def update(db, item_id, request):
    return crud.update(db, Payment, item_id, request)


def delete(db, item_id):
    return crud.delete(db, Payment, item_id)
