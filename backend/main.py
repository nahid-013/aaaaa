import asyncio
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.base import api_router
from core.config import settings
from telegram_bot import start_bot


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

def _build_public_url(path: str = "") -> str:
    base_url = settings.PUBLIC_BASE_URL.rstrip("/")
    if not path:
        return base_url
    return f"{base_url}/{path.lstrip('/')}"

origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/")
async def root():
    return {
        "message": "Welcome to Gatto Game API",
        "version": settings.VERSION,
        "docs": _build_public_url(f"{settings.API_V1_STR.strip('/')}/docs"),
        "frontend": settings.FRONTEND_BASE_URL,
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.get("/tonconnect-manifest.json")
async def tonconnect_manifest():
    """Serve TON Connect manifest for wallet integration"""
    return {
        "url": _build_public_url(),
        "name": "Gatto Game",
        "iconUrl": _build_public_url("icon.png"),
        "termsOfUseUrl": _build_public_url("terms"),
        "privacyPolicyUrl": _build_public_url("privacy"),
    }

@app.on_event("startup")
async def on_startup():
    asyncio.create_task(start_bot())
    print("🚀 FastAPI сервер и Telegram бот запущены!")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
