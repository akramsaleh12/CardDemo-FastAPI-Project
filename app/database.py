"""
Database connection setup.

Reads the connection string from the DATABASE_URL environment variable
(or a .env file, via python-dotenv), falling back to a sensible local
default. See .env.example for the format.
"""
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

load_dotenv()

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql+psycopg2://postgres:Ameena12@localhost:5432/carddemo",
)
DB_SCHEMA = os.environ.get("DB_SCHEMA", "carddemo")

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """FastAPI dependency: yields a DB session and always closes it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
