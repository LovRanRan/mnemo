from fastapi import FastAPI
from pydantic import BaseModel

from app.rate_limit import RateLimitMiddleware
from app.routers import cards, tags
from app.routers.auth import router as auth_router

app = FastAPI()
app.include_router(tags.router)
app.include_router(cards.router)
app.include_router(auth_router)
app.add_middleware(RateLimitMiddleware)

class HealthResponse(BaseModel):
    status: str

@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="OK")