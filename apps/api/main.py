from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import settings
from app_logging import setup_logging
from db.base import Base
from db.session import engine
from routers import anomalies, copilot, cost, findings, health, ingest, me, subscriptions, summary
from utils.rate_limit import rate_limiter


setup_logging(settings.log_level)


@asynccontextmanager
async def lifespan(app: FastAPI):
    if settings.environment.lower() in {"prod", "production"}:
        if settings.mock_mode:
            raise RuntimeError("MOCK_MODE cannot be enabled in production")
        if (
            not settings.demo_mode
            and (not settings.azure_client_id or not settings.azure_client_secret)
        ):
            raise RuntimeError(
                "Azure client credentials must be set in production unless DEMO_MODE=1"
            )
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="CloudPulse API", version="0.1.0", lifespan=lifespan)

frontend_origins = [
    origin.strip()
    for origin in settings.frontend_origin.split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=frontend_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def global_rate_limit(request: Request, call_next):
    client_host = request.client.host if request.client else "unknown"
    key = f"global:{client_host}:{request.url.path}"
    if not rate_limiter.allow(key):
        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            content={"detail": "Rate limit exceeded"},
        )
    return await call_next(request)

app.include_router(health.router)
app.include_router(me.router)
app.include_router(subscriptions.router)
app.include_router(ingest.router)
app.include_router(summary.router)
app.include_router(cost.router)
app.include_router(anomalies.router)
app.include_router(findings.router)
app.include_router(copilot.router)

