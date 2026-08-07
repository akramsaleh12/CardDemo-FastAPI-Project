"""
Pydantic schemas: request (Create/Update) and response (Read) models.
"""
from datetime import date, datetime, time
from decimal import Decimal
from typing import Optional, List

from pydantic import BaseModel, ConfigDict, Field


# ---------------------------------------------------------------------
# Customer
# ---------------------------------------------------------------------
class CustomerBase(BaseModel):
    first_name: str = ""
    middle_name: str = ""
    last_name: str = ""
    addr_line_1: str = ""
    addr_line_2: str = ""
    addr_line_3: str = ""
    addr_state_cd: Optional[str] = None
    addr_country_cd: Optional[str] = None
    addr_zip: Optional[str] = None
    phone_num_1: Optional[str] = None
    phone_num_2: Optional[str] = None
    ssn: Optional[str] = None
    govt_issued_id: Optional[str] = None
    date_of_birth: Optional[date] = None
    eft_account_id: Optional[str] = None
    pri_card_holder_ind: Optional[str] = None
    fico_credit_score: Optional[int] = None


class CustomerCreate(CustomerBase):
    cust_id: int


class CustomerUpdate(CustomerBase):
    pass


class Customer(CustomerBase):
    model_config = ConfigDict(from_attributes=True)
    cust_id: int


# ---------------------------------------------------------------------
# Account
# ---------------------------------------------------------------------
class AccountBase(BaseModel):
    active_status: str = "Y"
    curr_bal: Decimal = Decimal("0")
    credit_limit: Decimal = Decimal("0")
    cash_credit_limit: Decimal = Decimal("0")
    open_date: Optional[date] = None
    expiration_date: Optional[date] = None
    reissue_date: Optional[date] = None
    curr_cyc_credit: Decimal = Decimal("0")
    curr_cyc_debit: Decimal = Decimal("0")
    addr_zip: Optional[str] = None
    group_id: Optional[str] = None


class AccountCreate(AccountBase):
    acct_id: int


class AccountUpdate(AccountBase):
    pass


class Account(AccountBase):
    model_config = ConfigDict(from_attributes=True)
    acct_id: int


class AccountFull(Account):
    """Account enriched with its customer(s) and card(s) -- mirrors the
    join chain the CICS program COACTVWC performs online."""
    customers: List[Customer] = []
    cards: List["Card"] = []


# ---------------------------------------------------------------------
# Card
# ---------------------------------------------------------------------
class CardBase(BaseModel):
    acct_id: int
    cvv_cd: Optional[str] = None
    embossed_name: Optional[str] = None
    expiration_date: Optional[date] = None
    active_status: str = "Y"


class CardCreate(CardBase):
    card_num: str


class CardUpdate(BaseModel):
    cvv_cd: Optional[str] = None
    embossed_name: Optional[str] = None
    expiration_date: Optional[date] = None
    active_status: Optional[str] = None


class Card(CardBase):
    model_config = ConfigDict(from_attributes=True)
    card_num: str


AccountFull.model_rebuild()


# ---------------------------------------------------------------------
# Card cross-reference
# ---------------------------------------------------------------------
class CardXrefBase(BaseModel):
    xref_cust_id: int
    xref_acct_id: int


class CardXrefCreate(CardXrefBase):
    xref_card_num: str


class CardXref(CardXrefBase):
    model_config = ConfigDict(from_attributes=True)
    xref_card_num: str


# ---------------------------------------------------------------------
# Transaction type / category / disclosure group
# ---------------------------------------------------------------------
class TransactionTypeBase(BaseModel):
    tran_type_desc: str


class TransactionTypeCreate(TransactionTypeBase):
    tran_type: str


class TransactionType(TransactionTypeBase):
    model_config = ConfigDict(from_attributes=True)
    tran_type: str


class TransactionCategoryBase(BaseModel):
    tran_cat_type_desc: str


class TransactionCategoryCreate(TransactionCategoryBase):
    tran_type_cd: str
    tran_cat_cd: int


class TransactionCategory(TransactionCategoryBase):
    model_config = ConfigDict(from_attributes=True)
    tran_type_cd: str
    tran_cat_cd: int


class DisclosureGroupBase(BaseModel):
    int_rate: Decimal = Decimal("0")


class DisclosureGroupCreate(DisclosureGroupBase):
    acct_group_id: str
    tran_type_cd: str
    tran_cat_cd: int


class DisclosureGroup(DisclosureGroupBase):
    model_config = ConfigDict(from_attributes=True)
    acct_group_id: str
    tran_type_cd: str
    tran_cat_cd: int


# ---------------------------------------------------------------------
# Transaction category balance
# ---------------------------------------------------------------------
class TranCatBalanceBase(BaseModel):
    tran_cat_bal: Decimal = Decimal("0")


class TranCatBalanceCreate(TranCatBalanceBase):
    acct_id: int
    tran_type_cd: str
    tran_cat_cd: int


class TranCatBalance(TranCatBalanceBase):
    model_config = ConfigDict(from_attributes=True)
    acct_id: int
    tran_type_cd: str
    tran_cat_cd: int


# ---------------------------------------------------------------------
# Transaction (posted ledger) / Daily transaction (staging)
# ---------------------------------------------------------------------
class TransactionBase(BaseModel):
    tran_type_cd: str
    tran_cat_cd: int
    tran_source: Optional[str] = None
    tran_desc: Optional[str] = None
    tran_amt: Decimal
    merchant_id: Optional[int] = None
    merchant_name: Optional[str] = None
    merchant_city: Optional[str] = None
    merchant_zip: Optional[str] = None
    card_num: Optional[str] = None
    orig_ts: Optional[datetime] = None
    proc_ts: Optional[datetime] = None


class TransactionCreate(TransactionBase):
    tran_id: str


class Transaction(TransactionBase):
    model_config = ConfigDict(from_attributes=True)
    tran_id: str


class DailyTransactionBase(BaseModel):
    tran_id: Optional[str] = None
    tran_type_cd: Optional[str] = None
    tran_cat_cd: Optional[int] = None
    tran_source: Optional[str] = None
    tran_desc: Optional[str] = None
    tran_amt: Optional[Decimal] = None
    merchant_id: Optional[int] = None
    merchant_name: Optional[str] = None
    merchant_city: Optional[str] = None
    merchant_zip: Optional[str] = None
    card_num: Optional[str] = None
    orig_ts: Optional[datetime] = None
    proc_ts: Optional[datetime] = None


class DailyTransactionCreate(DailyTransactionBase):
    pass


class DailyTransaction(DailyTransactionBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


class DailyTransactionReject(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    tran_id: Optional[str] = None
    tran_type_cd: Optional[str] = None
    tran_cat_cd: Optional[int] = None
    tran_source: Optional[str] = None
    tran_desc: Optional[str] = None
    tran_amt: Optional[Decimal] = None
    card_num: Optional[str] = None
    reject_code: Optional[int] = None
    reject_reason: Optional[str] = None


# ---------------------------------------------------------------------
# App user (password never returned; write-only "password" field)
# ---------------------------------------------------------------------
class AppUserBase(BaseModel):
    first_name: str
    last_name: str
    usr_type: str = Field(pattern="^[AU]$")


class AppUserCreate(AppUserBase):
    usr_id: str
    password: str


class AppUserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    usr_type: Optional[str] = None
    password: Optional[str] = None


class AppUser(AppUserBase):
    model_config = ConfigDict(from_attributes=True)
    usr_id: str
    # NOTE: password_hash is intentionally excluded from the response model


# ---------------------------------------------------------------------
# Read-only: IMS pending-authorization / DB2 fraud archive
# ---------------------------------------------------------------------
class PendingAuthSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    acct_id: int
    cust_id: int
    auth_status: Optional[str] = None
    account_status: Optional[List[str]] = None
    credit_limit: Decimal
    cash_limit: Decimal
    credit_balance: Decimal
    cash_balance: Decimal
    approved_auth_cnt: int
    declined_auth_cnt: int
    approved_auth_amt: Decimal
    declined_auth_amt: Decimal


class PendingAuthDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    acct_id: int
    auth_date_9c: Optional[date] = None
    auth_time_9c: Optional[time] = None
    card_num: Optional[str] = None
    auth_type: Optional[str] = None
    auth_resp_code: Optional[str] = None
    auth_resp_reason: Optional[str] = None
    transaction_amt: Decimal
    approved_amt: Decimal
    merchant_id: Optional[str] = None
    merchant_name: Optional[str] = None
    transaction_id: Optional[str] = None
    match_status: Optional[str] = None
    auth_fraud: Optional[str] = None
    fraud_rpt_date: Optional[date] = None


class AuthFrds(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    card_num: str
    auth_ts: datetime
    auth_resp_code: Optional[str] = None
    auth_resp_reason: Optional[str] = None
    transaction_amt: Optional[Decimal] = None
    approved_amt: Optional[Decimal] = None
    merchant_id: Optional[str] = None
    merchant_name: Optional[str] = None
    transaction_id: Optional[str] = None
    match_status: Optional[str] = None
    auth_fraud: Optional[str] = None
    fraud_rpt_date: Optional[date] = None
    acct_id: Optional[int] = None
    cust_id: Optional[int] = None
