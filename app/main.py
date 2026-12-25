
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.routers.fpos import router as fpo_router

app = FastAPI(
    title="FPO Search API",
    description="Search and manage 100,000+ Farmer Producer Organisation records.",
    version="1.0.0",
)


# Standard format for HTTP errors
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException
):
    messages = {
        400: "BAD_REQUEST",
        401: "UNAUTHORIZED",
        403: "FORBIDDEN",
        404: "NOT_FOUND",
        405: "METHOD_NOT_ALLOWED",
    }

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": messages.get(
                    exc.status_code, "HTTP_ERROR"
                ),
                "message": str(exc.detail),
                "details": None,
            }
        },
        headers=exc.headers,
    )


# Standard format for request validation errors
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request validation failed",
                "details": exc.errors(),
            }
        },
    )


# Standard format for unexpected server errors
@app.exception_handler(Exception)
async def general_exception_handler(
    request: Request,
    exc: Exception
):
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected server error occurred",
                "details": None,
            }
        },
    )


app.include_router(fpo_router)


@app.get("/")
def home():
    return {
        "message": "FPO Search API is running!",
        "docs": "/docs"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}
