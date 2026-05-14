from fastapi import FastAPI
from pydantic import BaseModel

from app.correlation import CorrelationIdMiddleware
from app.logging_config import configure_logging
from app.rate_limit import RateLimitMiddleware
from app.routers import cards, tags
from app.routers.auth import router as auth_router

configure_logging()

app = FastAPI()
app.include_router(tags.router)
app.include_router(cards.router)
app.include_router(auth_router)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(CorrelationIdMiddleware)


class HealthResponse(BaseModel):
    status: str


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="OK")
