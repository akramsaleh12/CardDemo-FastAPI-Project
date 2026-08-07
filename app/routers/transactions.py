from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(tags=["Transactions"])


# --- Posted transaction ledger (TRANSACT) -------------------------------
@router.get("/transactions", response_model=list[schemas.Transaction])
def list_transactions(
    skip: int = 0,
    limit: int = Query(100, le=1000),
    card_num: str | None = None,
    db: Session = Depends(get_db),
):
    q = db.query(models.Transaction)
    if card_num:
        q = q.filter(models.Transaction.card_num == card_num)
    return q.order_by(models.Transaction.tran_id).offset(skip).limit(limit).all()


@router.get("/transactions/{tran_id}", response_model=schemas.Transaction)
def get_transaction(tran_id: str, db: Session = Depends(get_db)):
    obj = db.get(models.Transaction, tran_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return obj


@router.post("/transactions", response_model=schemas.Transaction, status_code=201)
def create_transaction(payload: schemas.TransactionCreate, db: Session = Depends(get_db)):
    """Directly insert a posted transaction (online-add pattern, like
    COTRN02C). For validated posting from the daily feed, use
    POST /daily-transactions/{id}/post instead."""
    if db.get(models.Transaction, payload.tran_id):
        raise HTTPException(status_code=409, detail="Transaction already exists")
    obj = models.Transaction(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


# --- Daily transaction staging (DALYTRAN) -------------------------------
@router.get("/daily-transactions", response_model=list[schemas.DailyTransaction])
def list_daily_transactions(
    skip: int = 0,
    limit: int = Query(100, le=1000),
    db: Session = Depends(get_db),
):
    return db.query(models.DailyTransaction).order_by(models.DailyTransaction.id).offset(skip).limit(limit).all()


@router.get("/daily-transactions/{id}", response_model=schemas.DailyTransaction)
def get_daily_transaction(id: int, db: Session = Depends(get_db)):
    obj = db.get(models.DailyTransaction, id)
    if not obj:
        raise HTTPException(status_code=404, detail="Daily transaction not found")
    return obj


@router.post("/daily-transactions", response_model=schemas.DailyTransaction, status_code=201)
def create_daily_transaction(payload: schemas.DailyTransactionCreate, db: Session = Depends(get_db)):
    obj = models.DailyTransaction(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.post("/daily-transactions/{id}/post")
def post_daily_transaction(id: int, db: Session = Depends(get_db)):
    """
    Validate and post a staged daily transaction into the permanent
    ledger -- a direct re-implementation of the batch program CBTRN02C's
    validation rules:
      100 INVALID CARD NUMBER FOUND     -- card not in card_xref
      101 ACCOUNT RECORD NOT FOUND      -- account not found
      102 OVERLIMIT TRANSACTION         -- would exceed credit_limit
      103 TRANSACTION AFTER ACCT EXPIRATION -- past expiration_date
    On success: inserts into `transaction`, updates `tran_cat_balance`
    and the account's balance/cycle totals, exactly as CBTRN02C does.
    On failure: inserts into `daily_transaction_reject` with the reject
    code/reason, and returns HTTP 422 with the same detail.
    """
    daily = db.get(models.DailyTransaction, id)
    if not daily:
        raise HTTPException(status_code=404, detail="Daily transaction not found")

    def reject(code: int, reason: str):
        db.add(models.DailyTransactionReject(
            tran_id=daily.tran_id, tran_type_cd=daily.tran_type_cd,
            tran_cat_cd=daily.tran_cat_cd, tran_source=daily.tran_source,
            tran_desc=daily.tran_desc, tran_amt=daily.tran_amt,
            card_num=daily.card_num, reject_code=code, reject_reason=reason,
        ))
        db.commit()
        raise HTTPException(status_code=422, detail={"reject_code": code, "reject_reason": reason})

    # 1500-A-LOOKUP-XREF
    xref = db.get(models.CardXref, daily.card_num) if daily.card_num else None
    if not xref:
        reject(100, "INVALID CARD NUMBER FOUND")

    # 1500-B-LOOKUP-ACCT
    account = db.get(models.Account, xref.xref_acct_id)
    if not account:
        reject(101, "ACCOUNT RECORD NOT FOUND")

    # Credit-limit check
    temp_bal = account.curr_cyc_credit - account.curr_cyc_debit + (daily.tran_amt or 0)
    if account.credit_limit < temp_bal:
        reject(102, "OVERLIMIT TRANSACTION")

    # Expiration check
    if account.expiration_date and daily.orig_ts and account.expiration_date < daily.orig_ts.date():
        reject(103, "TRANSACTION RECEIVED AFTER ACCT EXPIRATION")

    # 2000-POST-TRANSACTION
    posted = models.Transaction(
        tran_id=daily.tran_id, tran_type_cd=daily.tran_type_cd, tran_cat_cd=daily.tran_cat_cd,
        tran_source=daily.tran_source, tran_desc=daily.tran_desc, tran_amt=daily.tran_amt,
        merchant_id=daily.merchant_id, merchant_name=daily.merchant_name,
        merchant_city=daily.merchant_city, merchant_zip=daily.merchant_zip,
        card_num=daily.card_num, orig_ts=daily.orig_ts,
        proc_ts=datetime.now(timezone.utc).replace(tzinfo=None),
    )
    db.add(posted)

    # 2700-UPDATE-TCATBAL
    bal_key = (account.acct_id, daily.tran_type_cd, daily.tran_cat_cd)
    bal = db.get(models.TranCatBalance, bal_key)
    if bal:
        bal.tran_cat_bal += daily.tran_amt or 0
    else:
        db.add(models.TranCatBalance(
            acct_id=account.acct_id, tran_type_cd=daily.tran_type_cd,
            tran_cat_cd=daily.tran_cat_cd, tran_cat_bal=daily.tran_amt or 0,
        ))

    # 2800-UPDATE-ACCOUNT-REC
    account.curr_bal += daily.tran_amt or 0
    account.curr_cyc_debit += daily.tran_amt or 0

    db.commit()
    db.refresh(posted)
    return {"status": "posted", "transaction": schemas.Transaction.model_validate(posted)}


# --- Daily transaction rejects (read-only) -------------------------------
@router.get("/daily-transaction-rejects", response_model=list[schemas.DailyTransactionReject])
def list_daily_transaction_rejects(
    skip: int = 0,
    limit: int = Query(100, le=1000),
    db: Session = Depends(get_db),
):
    return (
        db.query(models.DailyTransactionReject)
        .order_by(models.DailyTransactionReject.id)
        .offset(skip).limit(limit).all()
    )
