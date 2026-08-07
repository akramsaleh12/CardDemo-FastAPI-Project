from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/card-xref", tags=["Card Cross-Reference"])


@router.get("", response_model=list[schemas.CardXref])
def list_card_xref(
    skip: int = 0,
    limit: int = Query(100, le=1000),
    acct_id: int | None = None,
    cust_id: int | None = None,
    db: Session = Depends(get_db),
):
    q = db.query(models.CardXref)
    if acct_id is not None:
        q = q.filter(models.CardXref.xref_acct_id == acct_id)
    if cust_id is not None:
        q = q.filter(models.CardXref.xref_cust_id == cust_id)
    return q.offset(skip).limit(limit).all()


@router.get("/{card_num}", response_model=schemas.CardXref)
def get_card_xref(card_num: str, db: Session = Depends(get_db)):
    obj = db.get(models.CardXref, card_num)
    if not obj:
        raise HTTPException(status_code=404, detail="Cross-reference not found")
    return obj


@router.post("", response_model=schemas.CardXref, status_code=201)
def create_card_xref(payload: schemas.CardXrefCreate, db: Session = Depends(get_db)):
    if db.get(models.CardXref, payload.xref_card_num):
        raise HTTPException(status_code=409, detail="Cross-reference already exists")
    obj = models.CardXref(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/{card_num}", status_code=204)
def delete_card_xref(card_num: str, db: Session = Depends(get_db)):
    obj = db.get(models.CardXref, card_num)
    if not obj:
        raise HTTPException(status_code=404, detail="Cross-reference not found")
    db.delete(obj)
    db.commit()
