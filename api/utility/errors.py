from fastapi import FastAPI, status
from fastapi.requests import Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError


class BecoException(Exception):
    """Base class for all custom exceptions."""

    def __init__(self, message: str, error_code: str, status_code: int):
        self.detail = {"message": message, "error_code": error_code}
        self.status_code = status_code


def create_exception_handler():
    async def exception_handler(request: Request, exc: Exception) -> JSONResponse:
        if isinstance(exc, BecoException):
            return JSONResponse(content=exc.detail, status_code=exc.status_code)
        return JSONResponse(
            content={"message": "An unexpected error occurred",
                     "error_code": "unexpected_error"}, status_code=500)

    return exception_handler


def register_all_errors(app: FastAPI):
    app.add_exception_handler(BecoException, create_exception_handler())

    @app.exception_handler(SQLAlchemyError)
    async def database_error_handler(request: Request, exc: SQLAlchemyError):
        return JSONResponse(
            content={"message": "Database error occurred", "error_code": "database_error"},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    @app.exception_handler(Exception)
    async def global_error_handler(request: Request, exc: Exception):
        return JSONResponse(
            content={"message": "Internal server error", "error_code": "server_error"},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
