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
    "http://localhost:5173",  # Vite default dev port
    "http://127.0.0.1:5173",
]

# Add ngrok/production frontend URL if configured
if settings.FRONTEND_BASE_URL and settings.FRONTEND_BASE_URL not in origins:
    origins.append(settings.FRONTEND_BASE_URL)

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
    frontend_url = settings.FRONTEND_BASE_URL or _build_public_url()

    manifest = {
        "url": frontend_url,
        "name": "Hunt Game",
        "iconUrl": "https://ton.org/download/ton_symbol.png",
        "termsOfUseUrl": frontend_url,
        "privacyPolicyUrl": frontend_url,
    }

    # Warn if using localhost
    is_localhost = "localhost" in frontend_url or "127.0.0.1" in frontend_url
    if is_localhost:
        print(f"\n⚠️  Manifest requested with localhost URL!")
        print(f"   URL: {frontend_url}")
        print(f"   TON Wallets cannot connect to localhost")
        print(f"   Use ngrok for TON Wallet testing\n")
    else:
        print(f"✅ Manifest served: {frontend_url}")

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
    print("\n" + "="*60)
    print("🚀 Hunt Game Server Started!")
    print("="*60)
    print(f"📡 Backend:  {settings.PUBLIC_BASE_URL}")
    print(f"🌐 Frontend: {settings.FRONTEND_BASE_URL}")
    print(f"📱 Mini App: {settings.TELEGRAM_MINI_APP_URL}")
    print(f"📋 Manifest: {settings.PUBLIC_BASE_URL}/tonconnect-manifest.json")
    print("="*60)

    # Check if using localhost (TON Wallet won't work)
    if "localhost" in settings.PUBLIC_BASE_URL or "127.0.0.1" in settings.PUBLIC_BASE_URL:
        print("\n⚠️  WARNING: Using localhost URLs")
        print("   TON Wallet connection will NOT work with localhost!")
        print("   To use TON Wallet:")
        print("   1. Run: ngrok http 8000")
        print("   2. Update backend/.env with ngrok URLs")
        print("   3. Update frontend/.env with ngrok URLs")
        print("   4. Restart both servers")
        print("   See SETUP_TON_WALLET.md for details\n")
    else:
        print("\n✅ Using public URLs - TON Wallet should work!")
        print(f"   Make sure to open frontend at: {settings.FRONTEND_BASE_URL}\n")

    print("="*60 + "\n")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
