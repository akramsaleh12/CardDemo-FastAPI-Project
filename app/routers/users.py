from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..security import hash_password

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("", response_model=list[schemas.AppUser])
def list_users(
    skip: int = 0,
    limit: int = Query(100, le=1000),
    db: Session = Depends(get_db),
):
    return db.query(models.AppUser).order_by(models.AppUser.usr_id).offset(skip).limit(limit).all()


@router.get("/{usr_id}", response_model=schemas.AppUser)
def get_user(usr_id: str, db: Session = Depends(get_db)):
    obj = db.get(models.AppUser, usr_id)
    if not obj:
        raise HTTPException(status_code=404, detail="User not found")
    return obj


@router.post("", response_model=schemas.AppUser, status_code=201)
def create_user(payload: schemas.AppUserCreate, db: Session = Depends(get_db)):
    if db.get(models.AppUser, payload.usr_id):
        raise HTTPException(status_code=409, detail="User already exists")
    obj = models.AppUser(
        usr_id=payload.usr_id,
        first_name=payload.first_name,
        last_name=payload.last_name,
        usr_type=payload.usr_type,
        password_hash=hash_password(payload.password),
    )
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/{usr_id}", response_model=schemas.AppUser)
def update_user(usr_id: str, payload: schemas.AppUserUpdate, db: Session = Depends(get_db)):
    obj = db.get(models.AppUser, usr_id)
    if not obj:
        raise HTTPException(status_code=404, detail="User not found")
    data = payload.model_dump(exclude_unset=True)
    if "password" in data:
        obj.password_hash = hash_password(data.pop("password"))
    for k, v in data.items():
        setattr(obj, k, v)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/{usr_id}", status_code=204)
def delete_user(usr_id: str, db: Session = Depends(get_db)):
    obj = db.get(models.AppUser, usr_id)
    if not obj:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(obj)
    db.commit()
