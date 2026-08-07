from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(tags=["Reference Data"])


# --- Transaction Types ------------------------------------------------
@router.get("/transaction-types", response_model=list[schemas.TransactionType])
def list_transaction_types(db: Session = Depends(get_db)):
    return db.query(models.TransactionType).order_by(models.TransactionType.tran_type).all()


@router.get("/transaction-types/{tran_type}", response_model=schemas.TransactionType)
def get_transaction_type(tran_type: str, db: Session = Depends(get_db)):
    obj = db.get(models.TransactionType, tran_type)
    if not obj:
        raise HTTPException(status_code=404, detail="Transaction type not found")
    return obj


@router.post("/transaction-types", response_model=schemas.TransactionType, status_code=201)
def create_transaction_type(payload: schemas.TransactionTypeCreate, db: Session = Depends(get_db)):
    if db.get(models.TransactionType, payload.tran_type):
        raise HTTPException(status_code=409, detail="Transaction type already exists")
    obj = models.TransactionType(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/transaction-types/{tran_type}", response_model=schemas.TransactionType)
def update_transaction_type(tran_type: str, payload: schemas.TransactionTypeBase, db: Session = Depends(get_db)):
    obj = db.get(models.TransactionType, tran_type)
    if not obj:
        raise HTTPException(status_code=404, detail="Transaction type not found")
    obj.tran_type_desc = payload.tran_type_desc
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/transaction-types/{tran_type}", status_code=204)
def delete_transaction_type(tran_type: str, db: Session = Depends(get_db)):
    obj = db.get(models.TransactionType, tran_type)
    if not obj:
        raise HTTPException(status_code=404, detail="Transaction type not found")
    db.delete(obj)
    db.commit()


# --- Transaction Categories --------------------------------------------
@router.get("/transaction-categories", response_model=list[schemas.TransactionCategory])
def list_transaction_categories(
    tran_type_cd: str | None = None,
    db: Session = Depends(get_db),
):
    q = db.query(models.TransactionCategory)
    if tran_type_cd:
        q = q.filter(models.TransactionCategory.tran_type_cd == tran_type_cd)
    return q.order_by(models.TransactionCategory.tran_type_cd, models.TransactionCategory.tran_cat_cd).all()


@router.get("/transaction-categories/{tran_type_cd}/{tran_cat_cd}", response_model=schemas.TransactionCategory)
def get_transaction_category(tran_type_cd: str, tran_cat_cd: int, db: Session = Depends(get_db)):
    obj = db.get(models.TransactionCategory, (tran_type_cd, tran_cat_cd))
    if not obj:
        raise HTTPException(status_code=404, detail="Transaction category not found")
    return obj


@router.post("/transaction-categories", response_model=schemas.TransactionCategory, status_code=201)
def create_transaction_category(payload: schemas.TransactionCategoryCreate, db: Session = Depends(get_db)):
    key = (payload.tran_type_cd, payload.tran_cat_cd)
    if db.get(models.TransactionCategory, key):
        raise HTTPException(status_code=409, detail="Transaction category already exists")
    if not db.get(models.TransactionType, payload.tran_type_cd):
        raise HTTPException(status_code=422, detail=f"Transaction type {payload.tran_type_cd} does not exist")
    obj = models.TransactionCategory(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/transaction-categories/{tran_type_cd}/{tran_cat_cd}", status_code=204)
def delete_transaction_category(tran_type_cd: str, tran_cat_cd: int, db: Session = Depends(get_db)):
    obj = db.get(models.TransactionCategory, (tran_type_cd, tran_cat_cd))
    if not obj:
        raise HTTPException(status_code=404, detail="Transaction category not found")
    db.delete(obj)
    db.commit()


# --- Disclosure Groups (interest rates) ---------------------------------
@router.get("/disclosure-groups", response_model=list[schemas.DisclosureGroup])
def list_disclosure_groups(
    acct_group_id: str | None = None,
    db: Session = Depends(get_db),
):
    q = db.query(models.DisclosureGroup)
    if acct_group_id:
        q = q.filter(models.DisclosureGroup.acct_group_id == acct_group_id)
    return q.all()


@router.get("/disclosure-groups/{acct_group_id}/{tran_type_cd}/{tran_cat_cd}", response_model=schemas.DisclosureGroup)
def get_disclosure_group(acct_group_id: str, tran_type_cd: str, tran_cat_cd: int, db: Session = Depends(get_db)):
    obj = db.get(models.DisclosureGroup, (acct_group_id, tran_type_cd, tran_cat_cd))
    if not obj:
        raise HTTPException(status_code=404, detail="Disclosure group row not found")
    return obj


@router.post("/disclosure-groups", response_model=schemas.DisclosureGroup, status_code=201)
def create_disclosure_group(payload: schemas.DisclosureGroupCreate, db: Session = Depends(get_db)):
    key = (payload.acct_group_id, payload.tran_type_cd, payload.tran_cat_cd)
    if db.get(models.DisclosureGroup, key):
        raise HTTPException(status_code=409, detail="Disclosure group row already exists")
    obj = models.DisclosureGroup(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/disclosure-groups/{acct_group_id}/{tran_type_cd}/{tran_cat_cd}", status_code=204)
def delete_disclosure_group(acct_group_id: str, tran_type_cd: str, tran_cat_cd: int, db: Session = Depends(get_db)):
    obj = db.get(models.DisclosureGroup, (acct_group_id, tran_type_cd, tran_cat_cd))
    if not obj:
        raise HTTPException(status_code=404, detail="Disclosure group row not found")
    db.delete(obj)
    db.commit()
