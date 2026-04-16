"""
Database configuration for SQLAlchemy 2.0 + FastAPI dependency injection.
"""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Format: postgresql://user:pass@host:port/dbname
DATABASE_URL = os.getenv(
    "DATABASE_URL", "sqlite:///./meditrack_appointment.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False} if "sqlite" in DATABASE_URL else {},
    echo=False  # Set True untuk debugging query SQL
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """FastAPI dependency: yields session, ensures cleanup after request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
