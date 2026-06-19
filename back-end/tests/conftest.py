"""
<<<<<<< HEAD
Pytest configuration for integration tests.
Uses an in-memory SQLite database to avoid needing a real PostgreSQL.
"""
import sys
from pathlib import Path

# Ensure the back-end package is importable
sys.path.insert(0, str(Path(__file__).parent.parent))
=======
Shared test fixtures.

Sets DATABASE_URL and TESTING env vars BEFORE any app code is imported so that
database.py picks up the SQLite URL and skips the PostgreSQL wait_for_db call.

Run tests with:
    pip install -r requirements-dev.txt
    pytest
"""
import os

# Must be set before any app module is imported
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ["TESTING"] = "1"
>>>>>>> antigravity

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
<<<<<<< HEAD
from sqlalchemy.pool import StaticPool

from app.database import get_db, Base
from app.main import app


@pytest.fixture(name="engine")
def engine_fixture():
    """Create an in-memory SQLite engine."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(name="session")
def session_fixture(engine):
    """Create a new database session for a test."""
    TestSession = sessionmaker(bind=engine)
    session = TestSession()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture(name="client")
def client_fixture(session):
    """FastAPI test client with a clean database session."""

    def override_get_db():
        try:
            yield session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
=======

from app.main import app
from app.database import get_db
from app.models import Base

# ── Dedicated in-memory SQLite engine for tests ────────────────
_engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
)
Base.metadata.create_all(bind=_engine)
_SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_engine)


@pytest.fixture()
def db():
    """Provide a transactional session that is rolled back after each test."""
    connection = _engine.connect()
    transaction = connection.begin()
    session = _SessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture()
def client(db):
    """Provide a FastAPI TestClient wired to the test database session."""
    def _override_get_db():
        try:
            yield db
            db.flush()
        except Exception:
            db.rollback()
            raise

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
>>>>>>> antigravity
