# from fastapi import Depends, FastAPI, status
# from fastapi.requests import Request
# from fastapi.responses import JSONResponse
# from sqlalchemy.exc import SQLAlchemyError

# from api.core.error_logs.service import ErrorLogService
# from sqlmodel.ext.asyncio.session import AsyncSession

# from api.db.main import get_session



# error_log_service = ErrorLogService()


# class BecoException(Exception):
#     """Base class for all custom exceptions."""

#     def __init__(self, message: str, error_code: str, status_code: int):
#         self.detail = {"message": message, "error_code": error_code}
#         self.status_code = status_code


# def create_exception_handler():
#     async def exception_handler(request: Request, exc: Exception) -> JSONResponse:
#         if isinstance(exc, BecoException):
#             return JSONResponse(content=exc.detail, status_code=exc.status_code)
#         return JSONResponse(
#             content={"message": "An unexpected error occurred",
#                      "error_code": "unexpected_error"}, status_code=500)

#     return exception_handler


# def register_all_errors(app: FastAPI):
#     app.add_exception_handler(BecoException, create_exception_handler())

#     @app.exception_handler(SQLAlchemyError)
#     async def database_error_handler(request: Request, exc: SQLAlchemyError,session: AsyncSession = Depends(get_session)):
#         await error_log_service.create_error_log(session, {
#         "error": str(exc),
#         "path": request.url.path,
#         "method": request.method,
#         "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
#         "trace_id": request.headers.get("trace_id", "N/A"),  # Example usage of a trace ID header
#     })
#         return JSONResponse(
#             content={"message": "Database error occurred", "error_code": "database_error"},
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#         )




#     @app.exception_handler(Exception)
#     async def global_error_handler(request: Request, exc: Exception,session: AsyncSession = Depends(get_session)):
#         await error_log_service.create_error_log(session, {
#         "error": str(exc),
#         "path": request.url.path,
#         "method": request.method,
#         "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
#         "trace_id": request.headers.get("trace_id", "N/A"),
#     })
#         return JSONResponse(
#             content={"message": "Internal server error", "error_code": "server_error"},
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#         )




from fastapi import FastAPI, Request, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from sqlmodel.ext.asyncio.session import AsyncSession
from api.core.error_logs.service import ErrorLogService
from api.db.main import get_session

app = FastAPI()
error_log_service = ErrorLogService()

class BecoException(Exception):
    def __init__(self, message: str, error_code: str, status_code: int):
        self.detail = {"message": message, "error_code": error_code}
        self.status_code = status_code

def create_exception_handler():
    async def exception_handler(request: Request, exc: Exception) -> JSONResponse:
        if isinstance(exc, BecoException):
            return JSONResponse(content=exc.detail, status_code=exc.status_code)
        return JSONResponse(content={"message": "An unexpected error occurred", "error_code": "unexpected_error"}, status_code=500)
    return exception_handler

def register_all_errors(app: FastAPI):
    app.add_exception_handler(BecoException, create_exception_handler())

    @app.exception_handler(SQLAlchemyError)
    async def database_error_handler(request: Request, exc: SQLAlchemyError):
        session = request.state.db  # Accessing the session set in the middleware
        await error_log_service.create_error_log(session, {
            "error": str(exc),
            "path": request.url.path,
            "method": request.method,
            "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
            "trace_id": request.headers.get("trace_id", "N/A"),
            "exc": exc  # Pass the exception object
        })
        return JSONResponse(
            content={"message": "Database error occurred", "error_code": "database_error"},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
    @app.exception_handler(Exception)
    async def global_error_handler(request: Request, exc: Exception):
        session = request.state.db  # Accessing the session set in the middleware
        await error_log_service.create_error_log(session, {
            "error": str(exc),
            "path": request.url.path,
            "method": request.method,
            "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
            "trace_id": request.headers.get("trace_id", "N/A"),
            "exc": exc  # Pass the exception object
        })
        return JSONResponse(
            content={"message": "Internal server error", "error_code": "server_error"},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
