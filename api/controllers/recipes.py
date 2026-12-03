from . import crud
from ..models.recipes import Recipe


def create(db, request):
    return crud.create(db, Recipe, request)


def read_all(db):
    return crud.read_all(db, Recipe)


def read_one(db, item_id):
    return crud.read_one(db, Recipe, item_id)


def update(db, item_id, request):
    return crud.update(db, Recipe, item_id, request)


def delete(db, item_id):
    return crud.delete(db, Recipe, item_id)
