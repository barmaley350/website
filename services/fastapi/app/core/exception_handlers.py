from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import MultipleResultsFound, NoResultFound


async def handle_no_result(
    _request: Request,
    _exc: NoResultFound,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": "Requested resource not found."},
    )


async def handle_multiple_results(
    _request: Request,
    _exc: MultipleResultsFound,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Unexpected multiple records found."},
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Register handlers for SQLAlchemy query result exceptions."""
    # FastAPI types handlers with a generic Exception argument, while the
    # handlers above intentionally narrow it to the corresponding exception.
    app.add_exception_handler(NoResultFound, handle_no_result)  # type: ignore[arg-type]
    app.add_exception_handler(MultipleResultsFound, handle_multiple_results)  # type: ignore[arg-type]
