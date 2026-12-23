
from fastapi import FastAPI

from app.routers.fpos import router as fpo_router

app = FastAPI(
    title="FPO Search API",
    description="Search and manage 100,000+ Farmer Producer Organisation records.",
    version="1.0.0",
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
