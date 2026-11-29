import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from starlette.exceptions import HTTPException

logger = logging.getLogger(__name__)


class AppError(Exception):
    def __init__(
        self,
        status_code: int,
        code: str,
        message: str,
        *,
        headers: dict[str, str] | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message
        self.headers = headers


def error_response(
    status_code: int,
    code: str,
    message: str,
    details: list[dict[str, Any]] | None = None,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    return JSONResponse(
        {"error": {"code": code, "message": message, "details": details or []}},
        status_code=status_code,
        headers=headers,
    )


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def handle_app_error(_: Request, error: AppError) -> JSONResponse:
        return error_response(
            error.status_code, error.code, error.message, headers=error.headers
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation(
        _: Request, error: RequestValidationError
    ) -> JSONResponse:
        # Never echo the submitted input: it can contain passwords and codes.
        details = [
            {
                "field": ".".join(str(part) for part in item["loc"][1:]),
                "message": item["msg"].removeprefix("Value error, "),
            }
            for item in error.errors()
        ]
        return error_response(
            422, "VALIDATION_ERROR", "Check the form fields.", details
        )

    @app.exception_handler(HTTPException)
    async def handle_http(_: Request, error: HTTPException) -> JSONResponse:
        return error_response(error.status_code, "HTTP_ERROR", str(error.detail))

    @app.exception_handler(IntegrityError)
    async def handle_integrity(request: Request, error: IntegrityError) -> JSONResponse:
        logger.warning("Integrity conflict on %s", request.url.path)
        return error_response(
            409, "CONFLICT", "The record changed at the same time. Please retry."
        )

    @app.exception_handler(Exception)
    async def handle_unexpected(request: Request, error: Exception) -> JSONResponse:
        logger.error("Unhandled error on %s", request.url.path, exc_info=error)
        return error_response(500, "INTERNAL_ERROR", "Something went wrong.")
