from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.db.database import Base, engine
from app.db import models  # noqa: F401
from app.api.routes.analysis import router

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name, version="0.1.0",
              description="API experimental de análise indicativa de possíveis fraudes digitais.")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)
app.include_router(router)

@app.get("/health")
def health():
    return {"status": "ok", "service": "volupes-sentinel-api"}
