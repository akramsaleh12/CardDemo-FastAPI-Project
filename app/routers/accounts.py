from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/accounts", tags=["Accounts"])


@router.get("", response_model=list[schemas.Account])
def list_accounts(
    skip: int = 0,
    limit: int = Query(100, le=1000),
    active_status: str | None = None,
    db: Session = Depends(get_db),
):
    q = db.query(models.Account)
    if active_status:
        q = q.filter(models.Account.active_status == active_status)
    return q.order_by(models.Account.acct_id).offset(skip).limit(limit).all()


@router.get("/{acct_id}", response_model=schemas.Account)
def get_account(acct_id: int, db: Session = Depends(get_db)):
    obj = db.get(models.Account, acct_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Account not found")
    return obj


@router.get("/{acct_id}/full", response_model=schemas.AccountFull)
def get_account_full(acct_id: int, db: Session = Depends(get_db)):
    """Account + its customer(s) + card(s) in one call -- mirrors the
    ACCTDAT -> CCXREF -> CARDDAT/CUSTDAT join chain the CICS program
    COACTVWC performs online."""
    account = db.get(models.Account, acct_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    xrefs = db.query(models.CardXref).filter(models.CardXref.xref_acct_id == acct_id).all()
    cust_ids = {x.xref_cust_id for x in xrefs}
    card_nums = {x.xref_card_num for x in xrefs}

    customers = (
        db.query(models.Customer).filter(models.Customer.cust_id.in_(cust_ids)).all()
        if cust_ids else []
    )
    cards = (
        db.query(models.Card).filter(models.Card.card_num.in_(card_nums)).all()
        if card_nums else []
    )

    result = schemas.AccountFull.model_validate(account)
    result.customers = [schemas.Customer.model_validate(c) for c in customers]
    result.cards = [schemas.Card.model_validate(c) for c in cards]
    return result


@router.post("", response_model=schemas.Account, status_code=201)
def create_account(payload: schemas.AccountCreate, db: Session = Depends(get_db)):
    if db.get(models.Account, payload.acct_id):
        raise HTTPException(status_code=409, detail="Account already exists")
    obj = models.Account(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/{acct_id}", response_model=schemas.Account)
def update_account(acct_id: int, payload: schemas.AccountUpdate, db: Session = Depends(get_db)):
    obj = db.get(models.Account, acct_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Account not found")
    for k, v in payload.model_dump().items():
        setattr(obj, k, v)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/{acct_id}", status_code=204)
def delete_account(acct_id: int, db: Session = Depends(get_db)):
    obj = db.get(models.Account, acct_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Account not found")
    db.delete(obj)
    db.commit()
