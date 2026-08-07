from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/cards", tags=["Cards"])


@router.get("", response_model=list[schemas.Card])
def list_cards(
    skip: int = 0,
    limit: int = Query(100, le=1000),
    acct_id: int | None = None,
    db: Session = Depends(get_db),
):
    q = db.query(models.Card)
    if acct_id is not None:
        q = q.filter(models.Card.acct_id == acct_id)
    return q.order_by(models.Card.card_num).offset(skip).limit(limit).all()


@router.get("/{card_num}", response_model=schemas.Card)
def get_card(card_num: str, db: Session = Depends(get_db)):
    obj = db.get(models.Card, card_num)
    if not obj:
        raise HTTPException(status_code=404, detail="Card not found")
    return obj


@router.post("", response_model=schemas.Card, status_code=201)
def create_card(payload: schemas.CardCreate, db: Session = Depends(get_db)):
    if db.get(models.Card, payload.card_num):
        raise HTTPException(status_code=409, detail="Card already exists")
    if not db.get(models.Account, payload.acct_id):
        raise HTTPException(status_code=422, detail=f"Account {payload.acct_id} does not exist")
    obj = models.Card(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/{card_num}", response_model=schemas.Card)
def update_card(card_num: str, payload: schemas.CardUpdate, db: Session = Depends(get_db)):
    obj = db.get(models.Card, card_num)
    if not obj:
        raise HTTPException(status_code=404, detail="Card not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/{card_num}", status_code=204)
def delete_card(card_num: str, db: Session = Depends(get_db)):
    obj = db.get(models.Card, card_num)
    if not obj:
        raise HTTPException(status_code=404, detail="Card not found")
    db.delete(obj)
    db.commit()
