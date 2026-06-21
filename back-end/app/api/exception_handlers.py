"""
Обробники винятків FastAPI для підкласів AppError.

Реєструються з main.py, щоб кожен підклас AppError автоматично
перетворювався на JSON-відповідь з помилкою — без ручних try/except у роутерах.
"""

import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.exceptions import AppError

logger = logging.getLogger(__name__)


def register_exception_handlers(app: FastAPI) -> None:
    """Реєструє єдиний обробник, який перехоплює всі підкласи AppError."""

    @app.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
        logger.warning(
            "%s %s → %d: %s",
            request.method,
            request.url.path,
            exc.status_code,
            exc.detail,
        )
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail},
        )