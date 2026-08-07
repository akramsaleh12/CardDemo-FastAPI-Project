from fastapi import FastAPI
from sqlalchemy import text

from .database import engine
from .routers import (
    customers, accounts, cards, card_xref, reference,
    transactions, tran_cat_balances, users, authorizations,
)

app = FastAPI(
    title="CardDemo API",
    description=(
        "REST API over the PostgreSQL database migrated from the AWS "
        "CardDemo mainframe application's VSAM, IMS, and DB2 data layers."
    ),
    version="1.0.0",
)

app.include_router(customers.router)
app.include_router(accounts.router)
app.include_router(cards.router)
app.include_router(card_xref.router)
app.include_router(reference.router)
app.include_router(transactions.router)
app.include_router(tran_cat_balances.router)
app.include_router(users.router)
app.include_router(authorizations.router)


@app.get("/", tags=["Health"])
def root():
    return {"service": "CardDemo API", "docs": "/docs"}


@app.get("/health", tags=["Health"])
def health():
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return {"status": "ok"}
