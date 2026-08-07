from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.get("", response_model=list[schemas.Customer])
def list_customers(
    skip: int = 0,
    limit: int = Query(100, le=1000),
    last_name: str | None = None,
    db: Session = Depends(get_db),
):
    q = db.query(models.Customer)
    if last_name:
        q = q.filter(models.Customer.last_name.ilike(f"%{last_name}%"))
    return q.order_by(models.Customer.cust_id).offset(skip).limit(limit).all()


@router.get("/{cust_id}", response_model=schemas.Customer)
def get_customer(cust_id: int, db: Session = Depends(get_db)):
    obj = db.get(models.Customer, cust_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Customer not found")
    return obj


@router.post("", response_model=schemas.Customer, status_code=201)
def create_customer(payload: schemas.CustomerCreate, db: Session = Depends(get_db)):
    if db.get(models.Customer, payload.cust_id):
        raise HTTPException(status_code=409, detail="Customer already exists")
    obj = models.Customer(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/{cust_id}", response_model=schemas.Customer)
def update_customer(cust_id: int, payload: schemas.CustomerUpdate, db: Session = Depends(get_db)):
    obj = db.get(models.Customer, cust_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Customer not found")
    for k, v in payload.model_dump().items():
        setattr(obj, k, v)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/{cust_id}", status_code=204)
def delete_customer(cust_id: int, db: Session = Depends(get_db)):
    obj = db.get(models.Customer, cust_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Customer not found")
    db.delete(obj)
    db.commit()
