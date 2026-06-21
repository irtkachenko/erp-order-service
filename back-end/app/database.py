import os
import time
import logging
from typing import Generator
from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import OperationalError

logger = logging.getLogger(__name__)

DATABASE_URL = os.environ["DATABASE_URL"]

engine_options = {"pool_pre_ping": True}
if DATABASE_URL.startswith("sqlite"):
    engine_options["connect_args"] = {"check_same_thread": False}
else:
    engine_options.update({"pool_size": 5, "max_overflow": 10})

engine = create_engine(DATABASE_URL, **engine_options)


if DATABASE_URL.startswith("sqlite"):
    @event.listens_for(engine, "connect")
    def _enable_sqlite_foreign_keys(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def wait_for_db(max_retries: int = 30, delay: int = 2) -> None:
    """Чекаємо, поки база даних стане доступною, повторюючи до max_retries разів."""
    for attempt in range(1, max_retries + 1):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info("Database connection established successfully")
            return
        except OperationalError as e:
            if attempt < max_retries:
                logger.warning(
                    f"Database not ready (attempt {attempt}/{max_retries}): {e}"
                )
                time.sleep(delay)
            else:
                logger.error(
                    f"Database connection failed after {max_retries} attempts"
                )
                raise


def get_db() -> Generator[Session, None, None]:
    """Залежність FastAPI, яка надає сесію бази даних.

    Transaction boundary:
      * If the request handler succeeds (no exception), the session is
        **committed** automatically — service / router code must NOT call
        ``db.commit()`` explicitly.
      * If any exception escapes the handler, the session is **rolled back**
        and re-raised.
    """
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()