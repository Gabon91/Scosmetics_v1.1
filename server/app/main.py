from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.api.router import api_router
from app.core.config import settings
from app.core.rate_limit import RateLimiter, rate_limit_middleware
from app.db.seed import seed_equipment, seed_site_content, seed_team, seed_treatments
from app.db.session import SessionLocal
from app.schemas.auth import PASSWORD_REQUIREMENTS


@asynccontextmanager
async def lifespan(application: FastAPI):
    application.state.rate_limiter = RateLimiter()
    with SessionLocal() as session:
        seed_treatments(session)
        seed_site_content(session)
        if settings.environment == "development":
            seed_equipment(session)
            seed_team(session)
    yield


app = FastAPI(
    title=settings.project_name,
    version="0.1.0",
    description="Public content and administrator CMS API for the SCosmetics website.",
    lifespan=lifespan,
)

app.add_middleware(BaseHTTPMiddleware, dispatch=rate_limit_middleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.exception_handler(RequestValidationError)
async def handle_request_validation(request: Request, error: RequestValidationError):
    if request.url.path == f"{settings.api_v1_prefix}/auth/password":
        return JSONResponse(
            status_code=422,
            content={"detail": PASSWORD_REQUIREMENTS},
        )
    return await request_validation_exception_handler(request, error)
