import asyncio
from typing import Any

from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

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

# CORS origins - include localhost and ngrok URLs
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

# Add ngrok/production frontend URL if configured
if settings.FRONTEND_BASE_URL and settings.FRONTEND_BASE_URL not in origins:
    origins.append(settings.FRONTEND_BASE_URL)

# For development: accept all ngrok.io and ngrok-free.app domains
if settings.ENVIRONMENT == "development":
    origins.extend([
        "https://*.ngrok-free.app",
        "https://*.ngrok.io",
    ])

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_origin_regex=r"https://.*\.ngrok-free\.app|https://.*\.ngrok\.io",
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


@app.options("/tonconnect-manifest.json")
async def tonconnect_manifest_options():
    """Handle OPTIONS request for TON Connect manifest (CORS preflight)"""
    return JSONResponse(
        content={},
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, OPTIONS",
            "Access-Control-Allow-Headers": "*",
        }
    )

@app.get("/tonconnect-manifest.json")
async def tonconnect_manifest():
    """Serve TON Connect manifest for wallet integration with proper CORS headers"""
    manifest = {
        "url": settings.FRONTEND_BASE_URL or _build_public_url(),
        "name": "Hunt Game",
        "iconUrl": "https://ton.org/download/ton_symbol.png",
        "termsOfUseUrl": settings.FRONTEND_BASE_URL or _build_public_url(),
        "privacyPolicyUrl": settings.FRONTEND_BASE_URL or _build_public_url(),
    }

    print(f"📋 Serving TON Connect manifest:")
    print(f"   URL: {manifest['url']}")
    print(f"   PUBLIC_BASE_URL: {settings.PUBLIC_BASE_URL}")
    print(f"   FRONTEND_BASE_URL: {settings.FRONTEND_BASE_URL}")

    # Return with explicit CORS headers for TON Connect
    return JSONResponse(
        content=manifest,
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, OPTIONS",
            "Access-Control-Allow-Headers": "*",
            "Content-Type": "application/json",
        }
    )

@app.on_event("startup")
async def on_startup():
    asyncio.create_task(start_bot())
    print("🚀 FastAPI сервер и Telegram бот запущены!")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
