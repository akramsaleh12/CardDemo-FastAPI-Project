from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(tags=["Authorizations (read-only)"])


# --- IMS-derived: pending authorization summary/detail -------------------
@router.get("/pending-auth-summary", response_model=list[schemas.PendingAuthSummary])
def list_pending_auth_summary(
    skip: int = 0, limit: int = Query(100, le=1000), db: Session = Depends(get_db)
):
    return db.query(models.PendingAuthSummary).offset(skip).limit(limit).all()


@router.get("/pending-auth-summary/{acct_id}", response_model=schemas.PendingAuthSummary)
def get_pending_auth_summary(acct_id: int, db: Session = Depends(get_db)):
    obj = db.get(models.PendingAuthSummary, acct_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Pending authorization summary not found")
    return obj


@router.get("/pending-auth-detail", response_model=list[schemas.PendingAuthDetail])
def list_pending_auth_detail(
    skip: int = 0,
    limit: int = Query(100, le=1000),
    acct_id: int | None = None,
    db: Session = Depends(get_db),
):
    q = db.query(models.PendingAuthDetail)
    if acct_id is not None:
        q = q.filter(models.PendingAuthDetail.acct_id == acct_id)
    return q.offset(skip).limit(limit).all()


# --- DB2-derived: authorization/fraud archive -----------------------------
@router.get("/authfrds", response_model=list[schemas.AuthFrds])
def list_authfrds(
    skip: int = 0,
    limit: int = Query(100, le=1000),
    card_num: str | None = None,
    db: Session = Depends(get_db),
):
    q = db.query(models.AuthFrds)
    if card_num:
        q = q.filter(models.AuthFrds.card_num == card_num)
    return q.order_by(models.AuthFrds.auth_ts.desc()).offset(skip).limit(limit).all()
