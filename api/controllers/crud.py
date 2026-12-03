from contextlib import contextmanager

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError


def create(db, model, request):
    item = model(**request.model_dump())
    with write_transaction(db):
        db.add(item)
    db.refresh(item)
    return item


def read_all(db, model):
    return db.query(model).order_by(model.id).all()


def read_one(db, model, item_id):
    item = db.get(model, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found.")
    return item


def update(db, model, item_id, request):
    item = read_one(db, model, item_id)
    with write_transaction(db):
        for field, value in request.model_dump(exclude_unset=True).items():
            if value is None and field not in ("description", "comment"):
                raise HTTPException(status_code=422, detail=f"{field} cannot be null.")
            setattr(item, field, value)
    db.refresh(item)
    return item


def delete(db, model, item_id):
    item = read_one(db, model, item_id)
    with write_transaction(db):
        db.query(model).filter(model.id == item.id).delete(synchronize_session=False)


@contextmanager
def write_transaction(db):
    try:
        yield
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="The change conflicts with an existing record or database constraint.",
        ) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="Could not save changes.") from exc
