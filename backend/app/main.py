import logging
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from app.core.config import settings
from app.db.database import Base, engine
from app.db import models  # noqa: F401
from app.api.routes.analysis import router

logger = logging.getLogger("sentinel")
Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name, version="1.0.0",
              description="API de análise indicativa de possíveis fraudes digitais. "
                          "As análises são estáticas: nenhum link é acessado e nenhum conteúdo é executado.")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_origin_regex=settings.cors_origin_regex or None,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
app.include_router(router)


@app.exception_handler(StarletteHTTPException)
async def http_error(_: Request, exc: StarletteHTTPException):
    return JSONResponse(status_code=exc.status_code, content={"detail": str(exc.detail)})


@app.exception_handler(RequestValidationError)
async def validation_error(_: Request, exc: RequestValidationError):
    fields = {str(e["loc"][-1]) for e in exc.errors() if e.get("loc")}
    detail = "Entrada inválida. Verifique o conteúdo enviado" + (f" ({', '.join(sorted(fields))})." if fields else ".")
    return JSONResponse(status_code=422, content={"detail": detail})


@app.exception_handler(Exception)
async def unexpected_error(_: Request, exc: Exception):
    logger.exception("Erro inesperado", exc_info=exc)
    return JSONResponse(status_code=500, content={"detail": "Erro interno ao processar a análise."})


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok", "service": "volupes-sentinel-api", "version": app.version}
