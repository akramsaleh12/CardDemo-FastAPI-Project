# CardDemo API

A REST API built with **FastAPI** over the PostgreSQL database migrated
from the AWS CardDemo mainframe application's VSAM, IMS, and DB2 data
layers. Every endpoint in this project has been tested end-to-end against
a live PostgreSQL database.

---

## Contents

- [Features](#features)
- [Project structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Setup](#setup)
- [Run](#run)
- [Endpoint reference](#endpoint-reference)
- [Example: validate and post a daily transaction](#example-validate-and-post-a-daily-transaction)
- [Security notes](#security-notes)
- [Troubleshooting](#troubleshooting)

---

## Features

- Full CRUD for all reference and master-data tables (customers, accounts,
  cards, users, transaction types/categories, disclosure groups)
- An enriched `GET /accounts/{acct_id}/full` endpoint that reproduces the
  same `ACCTDAT → CCXREF → CARDDAT/CUSTDAT` join chain the original CICS
  program `COACTVWC` performs online
- A `POST /daily-transactions/{id}/post` endpoint that **re-implements the
  actual validation logic from the batch program `CBTRN02C`**: invalid
  card, account not found, over credit limit, and post-expiration checks
  — rejected transactions are written to `daily_transaction_reject` with
  the same reject codes (100/101/102/103) the mainframe used, and
  successful postings update the transaction ledger, category balances,
  and account balance exactly as the batch job does
- Passwords are bcrypt-hashed server-side; `password_hash` is never
  returned in any API response
- Auto-generated interactive docs at `/docs` (Swagger UI) and `/redoc`

## Project structure

```
FastAPI project/
├── app/
│   ├── __init__.py
│   ├── main.py               FastAPI app assembly, health check
│   ├── database.py           SQLAlchemy engine/session setup (reads DATABASE_URL)
│   ├── models.py             ORM models (mirrors the carddemo schema exactly)
│   ├── schemas.py            Pydantic request/response models
│   ├── security.py           bcrypt password hashing
│   └── routers/
│       ├── __init__.py
│       ├── customers.py
│       ├── accounts.py        includes GET /accounts/{id}/full
│       ├── cards.py
│       ├── card_xref.py
│       ├── reference.py       transaction types, categories, disclosure groups
│       ├── transactions.py    includes POST /daily-transactions/{id}/post
│       ├── tran_cat_balances.py
│       ├── users.py           password hashing on create/update
│       └── authorizations.py  IMS/DB2 read-only endpoints
├── app.zip                   Original mainframe source (COBOL/JCL/BMS/copybooks) — kept for reference
├── requirements.txt
├── .env.example               Template for your local .env (copy, don't commit the real one)
└── README.md                  This file
```

> This API expects the `carddemo` PostgreSQL schema to already exist —
> see the companion **Migration DB to PostgreSQL DB** project to create
> and populate it first.

## Prerequisites

- **Python 3.10+**
- A running PostgreSQL instance with the `carddemo` schema already loaded
- pip packages (installed in the next step): `fastapi`, `uvicorn`,
  `sqlalchemy`, `psycopg2-binary`, `pydantic`, `python-dotenv`, `bcrypt`

## Setup

```powershell
cd "FastAPI project"
pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```

In `.env`, set your real connection string:
```
DATABASE_URL=postgresql+psycopg2://postgres:YOUR_PASSWORD@localhost:5432/carddemo
DB_SCHEMA=carddemo
```
No quotes, no spaces around `=`. See [Security notes](#security-notes)
for why this file must never be shared or committed.

## Run

**Always run from this folder** (the one containing `app/`, not from
inside `app/` itself):
```powershell
python -m uvicorn app.main:app --reload
```

Then open **http://127.0.0.1:8000/docs** for the interactive API
explorer — every endpoint can be tried directly from the browser.

Quick sanity check before anything else:
```powershell
curl http://127.0.0.1:8000/health
```
Should return `{"status":"ok"}`. If it doesn't, see
[Troubleshooting](#troubleshooting) below.

## Endpoint reference

| Resource | Endpoints |
|---|---|
| Customers | `GET/POST /customers`, `GET/PUT/DELETE /customers/{cust_id}` |
| Accounts | `GET/POST /accounts`, `GET/PUT/DELETE /accounts/{acct_id}`, `GET /accounts/{acct_id}/full` |
| Cards | `GET/POST /cards`, `GET/PUT/DELETE /cards/{card_num}` (filter list by `?acct_id=`) |
| Card cross-reference | `GET/POST /card-xref`, `GET/DELETE /card-xref/{card_num}` |
| Transaction types | `GET/POST /transaction-types`, `GET/PUT/DELETE /transaction-types/{tran_type}` |
| Transaction categories | `GET/POST /transaction-categories`, `GET/DELETE /transaction-categories/{type}/{cat}` |
| Disclosure groups | `GET/POST /disclosure-groups`, `GET/DELETE /disclosure-groups/{group}/{type}/{cat}` |
| Tran. category balances | `GET/POST /tran-cat-balances`, `GET /tran-cat-balances/{acct}/{type}/{cat}` |
| Transactions (posted) | `GET/POST /transactions`, `GET /transactions/{tran_id}` |
| Daily transactions (staging) | `GET/POST /daily-transactions`, `GET /daily-transactions/{id}`, **`POST /daily-transactions/{id}/post`** |
| Daily transaction rejects | `GET /daily-transaction-rejects` |
| Users | `GET/POST /users`, `GET/PUT/DELETE /users/{usr_id}` |
| Pending authorizations (IMS) | `GET /pending-auth-summary`, `GET /pending-auth-summary/{acct_id}`, `GET /pending-auth-detail` |
| Fraud archive (DB2) | `GET /authfrds` |
| Health | `GET /health`, `GET /` |

Most list endpoints support `?skip=` / `?limit=` pagination and one or
more filter query parameters — see `/docs` for the full, exact parameter
list per endpoint.

## Example: validate and post a daily transaction

```bash
curl -X POST http://127.0.0.1:8000/daily-transactions/301/post
```
Success response:
```json
{"status": "posted", "transaction": {...}}
```
Rejected response (HTTP 422):
```json
{"detail": {"reject_code": 100, "reject_reason": "INVALID CARD NUMBER FOUND"}}
```

## Security notes

- **Never commit or share your `.env` file.** It contains your real
  database password. Only `.env.example` (with a placeholder) belongs in
  version control or in anything you send to someone else.
- `app/database.py` has a hardcoded fallback connection string for local
  development convenience. **Replace the password in that fallback** with
  a placeholder before sharing this project, or better, remove the
  fallback value entirely so the app refuses to start without a real
  `DATABASE_URL` set:
  ```python
  DATABASE_URL = os.environ["DATABASE_URL"]  # raises clearly if unset, instead of a silent wrong default
  ```
- If you ever add a `.gitignore`, include:
  ```
  .env
  .env.*
  !.env.example
  __pycache__/
  *.pyc
  ```
- Passwords for `app_user` are bcrypt-hashed server-side and never
  returned by the API — the mainframe source stored them in cleartext,
  which this project intentionally does not carry forward.
- This API does not implement its own authentication/authorization (no
  login required to call it) — it's meant to sit behind your own auth
  layer (API gateway, OAuth proxy, etc.) in any real deployment.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'app'` | You're running `uvicorn` from the wrong folder, or from inside `app/` itself. `cd` to the folder containing `app/` (this project's root) and run `python -m uvicorn app.main:app --reload` from there. |
| `500 Internal Server Error` on every endpoint, including `/health` | Almost always a database connection problem. Check `.env` has the correct `DATABASE_URL`, and that PostgreSQL is running (`Get-Service -Name "*postgresql*"`). |
| Still 500 after fixing `.env` | A stale `uvicorn` process from an earlier run may still be holding port 8000 and silently absorbing your requests. Kill all Python processes (`Get-Process python | Stop-Process -Force`), confirm port 8000 is free (`Get-NetTCPConnection -LocalPort 8000`), then restart `uvicorn` fresh in a single terminal and watch its output directly (don't redirect to a log file while debugging). |
| Want to see the real error | The traceback only appears in the terminal running `uvicorn`, not in the API response body (FastAPI hides internals by default). Scroll up in that terminal after the failing request. |
| `psql` command not found | It's not on PATH by default on Windows. Call it with its full path instead, e.g. `& "C:\Program Files\PostgreSQL\<version>\bin\psql.exe" -U postgres -h localhost -d carddemo`. |
| Password authentication failed | Confirm the password with the `psql` command above — if that also fails, the password itself (not the app) is wrong. |


