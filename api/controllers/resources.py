from . import crud
from ..models.resources import Resource


def create(db, request):
    return crud.create(db, Resource, request)


def read_all(db):
    return crud.read_all(db, Resource)


def read_one(db, item_id):
    return crud.read_one(db, Resource, item_id)


def update(db, item_id, request):
    return crud.update(db, Resource, item_id, request)


def delete(db, item_id):
    return crud.delete(db, Resource, item_id)
