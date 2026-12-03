from fastapi import HTTPException, Response
from sqlalchemy.exc import IntegrityError, SQLAlchemyError


def read_all(db, model):
    return db.query(model).order_by(model.id).all()


def read_one(db, model, item_id):
    item = db.get(model, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Id not found.")
    return item


def save(db, item):
    try:
        db.add(item)
        db.commit()
        db.refresh(item)
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Invalid related record, duplicate value, or database constraint.",
        ) from error
    except SQLAlchemyError as error:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database operation failed.") from error
    return item


def create(db, model, request):
    return save(db, model(**request.model_dump()))


def update(db, model, item_id, request):
    item = read_one(db, model, item_id)
    data = request.model_dump(exclude_unset=True)
    for name, value in data.items():
        if value is None and not model.__table__.columns[name].nullable:
            raise HTTPException(status_code=422, detail=f"{name} cannot be null.")
        setattr(item, name, value)
    return save(db, item)


def delete(db, model, item_id):
    item = read_one(db, model, item_id)
    try:
        # A direct delete preserves database foreign-key restrictions.
        db.query(model).filter(model.id == item.id).delete(synchronize_session=False)
        db.commit()
    except SQLAlchemyError as error:
        db.rollback()
        raise HTTPException(
            status_code=400, detail="Cannot delete a record with related records."
        ) from error
    return Response(status_code=204)
