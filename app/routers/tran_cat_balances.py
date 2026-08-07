from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/tran-cat-balances", tags=["Transaction Category Balances"])


@router.get("", response_model=list[schemas.TranCatBalance])
def list_tran_cat_balances(
    skip: int = 0,
    limit: int = Query(100, le=1000),
    acct_id: int | None = None,
    db: Session = Depends(get_db),
):
    q = db.query(models.TranCatBalance)
    if acct_id is not None:
        q = q.filter(models.TranCatBalance.acct_id == acct_id)
    return q.offset(skip).limit(limit).all()


@router.get("/{acct_id}/{tran_type_cd}/{tran_cat_cd}", response_model=schemas.TranCatBalance)
def get_tran_cat_balance(acct_id: int, tran_type_cd: str, tran_cat_cd: int, db: Session = Depends(get_db)):
    obj = db.get(models.TranCatBalance, (acct_id, tran_type_cd, tran_cat_cd))
    if not obj:
        raise HTTPException(status_code=404, detail="Balance row not found")
    return obj


@router.post("", response_model=schemas.TranCatBalance, status_code=201)
def create_tran_cat_balance(payload: schemas.TranCatBalanceCreate, db: Session = Depends(get_db)):
    key = (payload.acct_id, payload.tran_type_cd, payload.tran_cat_cd)
    if db.get(models.TranCatBalance, key):
        raise HTTPException(status_code=409, detail="Balance row already exists")
    obj = models.TranCatBalance(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj
