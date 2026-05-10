from fastapi import FastAPI
from pydantic import BaseModel

from app.routers import cards, tags

app = FastAPI()
app.include_router(tags.router)
app.include_router(cards.router)


class HealthResponse(BaseModel):
    status: str

@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="OK")