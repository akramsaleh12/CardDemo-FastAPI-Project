"""
SQLAlchemy ORM models for the `carddemo` schema.

Column names/types mirror exactly what 01_schema/*.sql created (verified
against the live database's information_schema before writing this file).
"""
from sqlalchemy import (
    Column, String, BigInteger, Integer, SmallInteger, Numeric, Date,
    DateTime, Time, ForeignKey, ForeignKeyConstraint, ARRAY, CHAR,
)
from sqlalchemy.orm import relationship

from .database import Base, DB_SCHEMA


class Customer(Base):
    __tablename__ = "customer"
    __table_args__ = {"schema": DB_SCHEMA}

    cust_id = Column(BigInteger, primary_key=True)
    first_name = Column(String(25), nullable=False, default="")
    middle_name = Column(String(25), nullable=False, default="")
    last_name = Column(String(25), nullable=False, default="")
    addr_line_1 = Column(String(50), nullable=False, default="")
    addr_line_2 = Column(String(50), nullable=False, default="")
    addr_line_3 = Column(String(50), nullable=False, default="")
    addr_state_cd = Column(CHAR(2))
    addr_country_cd = Column(CHAR(3))
    addr_zip = Column(String(10))
    phone_num_1 = Column(String(15))
    phone_num_2 = Column(String(15))
    ssn = Column(CHAR(9))
    govt_issued_id = Column(String(20))
    date_of_birth = Column(Date)
    eft_account_id = Column(String(10))
    pri_card_holder_ind = Column(CHAR(1))
    fico_credit_score = Column(SmallInteger)


class Account(Base):
    __tablename__ = "account"
    __table_args__ = {"schema": DB_SCHEMA}

    acct_id = Column(BigInteger, primary_key=True)
    active_status = Column(CHAR(1), nullable=False, default="Y")
    curr_bal = Column(Numeric(12, 2), nullable=False, default=0)
    credit_limit = Column(Numeric(12, 2), nullable=False, default=0)
    cash_credit_limit = Column(Numeric(12, 2), nullable=False, default=0)
    open_date = Column(Date)
    expiration_date = Column(Date)
    reissue_date = Column(Date)
    curr_cyc_credit = Column(Numeric(12, 2), nullable=False, default=0)
    curr_cyc_debit = Column(Numeric(12, 2), nullable=False, default=0)
    addr_zip = Column(String(10))
    group_id = Column(String(10))


class Card(Base):
    __tablename__ = "card"
    __table_args__ = {"schema": DB_SCHEMA}

    card_num = Column(CHAR(16), primary_key=True)
    acct_id = Column(BigInteger, ForeignKey(f"{DB_SCHEMA}.account.acct_id"), nullable=False)
    cvv_cd = Column(CHAR(3))
    embossed_name = Column(String(50))
    expiration_date = Column(Date)
    active_status = Column(CHAR(1), nullable=False, default="Y")


class CardXref(Base):
    __tablename__ = "card_xref"
    __table_args__ = {"schema": DB_SCHEMA}

    xref_card_num = Column(CHAR(16), ForeignKey(f"{DB_SCHEMA}.card.card_num"), primary_key=True)
    xref_cust_id = Column(BigInteger, ForeignKey(f"{DB_SCHEMA}.customer.cust_id"), nullable=False)
    xref_acct_id = Column(BigInteger, ForeignKey(f"{DB_SCHEMA}.account.acct_id"), nullable=False)


class TransactionType(Base):
    __tablename__ = "transaction_type"
    __table_args__ = {"schema": DB_SCHEMA}

    tran_type = Column(CHAR(2), primary_key=True)
    tran_type_desc = Column(String(50), nullable=False)


class TransactionCategory(Base):
    __tablename__ = "transaction_category"
    __table_args__ = (
        ForeignKeyConstraint(["tran_type_cd"], [f"{DB_SCHEMA}.transaction_type.tran_type"]),
        {"schema": DB_SCHEMA},
    )

    tran_type_cd = Column(CHAR(2), primary_key=True)
    tran_cat_cd = Column(SmallInteger, primary_key=True)
    tran_cat_type_desc = Column(String(50), nullable=False)


class DisclosureGroup(Base):
    __tablename__ = "disclosure_group"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tran_type_cd", "tran_cat_cd"],
            [f"{DB_SCHEMA}.transaction_category.tran_type_cd", f"{DB_SCHEMA}.transaction_category.tran_cat_cd"],
        ),
        {"schema": DB_SCHEMA},
    )

    acct_group_id = Column(String(10), primary_key=True)
    tran_type_cd = Column(CHAR(2), primary_key=True)
    tran_cat_cd = Column(SmallInteger, primary_key=True)
    int_rate = Column(Numeric(6, 2), nullable=False, default=0)


class TranCatBalance(Base):
    __tablename__ = "tran_cat_balance"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tran_type_cd", "tran_cat_cd"],
            [f"{DB_SCHEMA}.transaction_category.tran_type_cd", f"{DB_SCHEMA}.transaction_category.tran_cat_cd"],
        ),
        {"schema": DB_SCHEMA},
    )

    acct_id = Column(BigInteger, ForeignKey(f"{DB_SCHEMA}.account.acct_id"), primary_key=True)
    tran_type_cd = Column(CHAR(2), primary_key=True)
    tran_cat_cd = Column(SmallInteger, primary_key=True)
    tran_cat_bal = Column(Numeric(11, 2), nullable=False, default=0)


class Transaction(Base):
    __tablename__ = "transaction"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tran_type_cd", "tran_cat_cd"],
            [f"{DB_SCHEMA}.transaction_category.tran_type_cd", f"{DB_SCHEMA}.transaction_category.tran_cat_cd"],
        ),
        {"schema": DB_SCHEMA},
    )

    tran_id = Column(CHAR(16), primary_key=True)
    tran_type_cd = Column(CHAR(2), ForeignKey(f"{DB_SCHEMA}.transaction_type.tran_type"), nullable=False)
    tran_cat_cd = Column(SmallInteger, nullable=False)
    tran_source = Column(String(10))
    tran_desc = Column(String(100))
    tran_amt = Column(Numeric(11, 2), nullable=False)
    merchant_id = Column(BigInteger)
    merchant_name = Column(String(50))
    merchant_city = Column(String(50))
    merchant_zip = Column(String(10))
    card_num = Column(CHAR(16), ForeignKey(f"{DB_SCHEMA}.card.card_num"))
    orig_ts = Column(DateTime)
    proc_ts = Column(DateTime)


class DailyTransaction(Base):
    __tablename__ = "daily_transaction"
    __table_args__ = {"schema": DB_SCHEMA}

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    tran_id = Column(CHAR(16))
    tran_type_cd = Column(CHAR(2))
    tran_cat_cd = Column(SmallInteger)
    tran_source = Column(String(10))
    tran_desc = Column(String(100))
    tran_amt = Column(Numeric(11, 2))
    merchant_id = Column(BigInteger)
    merchant_name = Column(String(50))
    merchant_city = Column(String(50))
    merchant_zip = Column(String(10))
    card_num = Column(CHAR(16))
    orig_ts = Column(DateTime)
    proc_ts = Column(DateTime)


class DailyTransactionReject(Base):
    __tablename__ = "daily_transaction_reject"
    __table_args__ = {"schema": DB_SCHEMA}

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    tran_id = Column(CHAR(16))
    tran_type_cd = Column(CHAR(2))
    tran_cat_cd = Column(SmallInteger)
    tran_source = Column(String(10))
    tran_desc = Column(String(100))
    tran_amt = Column(Numeric(11, 2))
    card_num = Column(CHAR(16))
    reject_code = Column(SmallInteger)
    reject_reason = Column(String(100))


class AppUser(Base):
    __tablename__ = "app_user"
    __table_args__ = {"schema": DB_SCHEMA}

    usr_id = Column(CHAR(8), primary_key=True)
    first_name = Column(String(20), nullable=False)
    last_name = Column(String(20), nullable=False)
    password_hash = Column(String(100), nullable=False)
    usr_type = Column(CHAR(1), nullable=False)


class PendingAuthSummary(Base):
    __tablename__ = "pending_auth_summary"
    __table_args__ = {"schema": DB_SCHEMA}

    acct_id = Column(BigInteger, ForeignKey(f"{DB_SCHEMA}.account.acct_id"), primary_key=True)
    cust_id = Column(BigInteger, ForeignKey(f"{DB_SCHEMA}.customer.cust_id"), nullable=False)
    auth_status = Column(CHAR(1))
    account_status = Column(ARRAY(CHAR(2)))
    credit_limit = Column(Numeric(11, 2), nullable=False, default=0)
    cash_limit = Column(Numeric(11, 2), nullable=False, default=0)
    credit_balance = Column(Numeric(11, 2), nullable=False, default=0)
    cash_balance = Column(Numeric(11, 2), nullable=False, default=0)
    approved_auth_cnt = Column(Integer, nullable=False, default=0)
    declined_auth_cnt = Column(Integer, nullable=False, default=0)
    approved_auth_amt = Column(Numeric(11, 2), nullable=False, default=0)
    declined_auth_amt = Column(Numeric(11, 2), nullable=False, default=0)


class PendingAuthDetail(Base):
    __tablename__ = "pending_auth_detail"
    __table_args__ = {"schema": DB_SCHEMA}

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    acct_id = Column(BigInteger, ForeignKey(f"{DB_SCHEMA}.pending_auth_summary.acct_id"), nullable=False)
    auth_date_9c = Column(Date)
    auth_time_9c = Column(Time)
    auth_orig_date = Column(String(6))
    auth_orig_time = Column(String(6))
    card_num = Column(CHAR(16), ForeignKey(f"{DB_SCHEMA}.card.card_num"))
    auth_type = Column(String(4))
    card_expiry_date = Column(String(4))
    message_type = Column(String(6))
    message_source = Column(String(6))
    auth_id_code = Column(String(6))
    auth_resp_code = Column(CHAR(2))
    auth_resp_reason = Column(CHAR(4))
    processing_code = Column(CHAR(6))
    transaction_amt = Column(Numeric(12, 2), nullable=False)
    approved_amt = Column(Numeric(12, 2), nullable=False, default=0)
    merchant_category_code = Column(String(4))
    acqr_country_code = Column(String(3))
    pos_entry_mode = Column(SmallInteger)
    merchant_id = Column(String(15))
    merchant_name = Column(String(22))
    merchant_city = Column(String(13))
    merchant_state = Column(CHAR(2))
    merchant_zip = Column(String(9))
    transaction_id = Column(CHAR(15))
    match_status = Column(CHAR(1))
    auth_fraud = Column(CHAR(1))
    fraud_rpt_date = Column(Date)


class AuthFrds(Base):
    __tablename__ = "authfrds"
    __table_args__ = {"schema": DB_SCHEMA}

    card_num = Column(CHAR(16), ForeignKey(f"{DB_SCHEMA}.card.card_num"), primary_key=True)
    auth_ts = Column(DateTime, primary_key=True)
    auth_type = Column(CHAR(4))
    card_expiry_date = Column(CHAR(4))
    message_type = Column(String(6))
    message_source = Column(String(6))
    auth_id_code = Column(String(6))
    auth_resp_code = Column(CHAR(2))
    auth_resp_reason = Column(CHAR(4))
    processing_code = Column(CHAR(6))
    transaction_amt = Column(Numeric(12, 2))
    approved_amt = Column(Numeric(12, 2))
    merchant_category_code = Column(CHAR(4))
    acqr_country_code = Column(CHAR(3))
    pos_entry_mode = Column(SmallInteger)
    merchant_id = Column(String(15))
    merchant_name = Column(String(22))
    merchant_city = Column(CHAR(13))
    merchant_state = Column(CHAR(2))
    merchant_zip = Column(String(9))
    transaction_id = Column(String(15))
    match_status = Column(CHAR(1))
    auth_fraud = Column(CHAR(1))
    fraud_rpt_date = Column(Date)
    acct_id = Column(BigInteger, ForeignKey(f"{DB_SCHEMA}.account.acct_id"))
    cust_id = Column(BigInteger, ForeignKey(f"{DB_SCHEMA}.customer.cust_id"))
