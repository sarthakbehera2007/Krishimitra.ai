"""
KrishiMitra AI - FastAPI Main Application
Production-ready with middleware, CORS, rate limiting, monitoring
"""
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from loguru import logger
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.middleware import SlowAPIMiddleware
from slowapi.errors import RateLimitExceeded

from app.core.config import settings
from app.db.mongodb import connect_to_mongo, close_mongo_connection
from app.api.routes import auth, chat, farmers, weather, disease, crops, market, schemes, soil, reports


# ── Application Lifespan ───────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    logger.info(f"🌾 Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    await connect_to_mongo()
    logger.success("All services initialized. KrishiMitra AI is ready!")
    yield
    await close_mongo_connection()
    logger.info("KrishiMitra AI shut down gracefully")


# ── Rate Limiter ───────────────────────────────────────────────────────
limiter = Limiter(key_func=get_remote_address)


# ── FastAPI App ────────────────────────────────────────────────────────
app = FastAPI(
    title="KrishiMitra AI API",
    description="""
    ## 🌾 KrishiMitra AI — Agentic Smart Farming Advisor

    Built with **IBM Granite 4.0**, **watsonx.ai**, **LangFlow**, and **RAG** for IBM SkillsBuild AICTE 2026.

    ### Features
    - 🤖 **13 Autonomous AI Agents** for specialized farming advice
    - 🌱 **Crop Recommendations** based on soil, weather, and season
    - 🔬 **Disease Detection** from plant images
    - ☁️ **Weather Intelligence** with farming advisories
    - 💰 **Market Price Analysis** with MSP comparison
    - 🏛️ **Government Scheme Eligibility** checker
    - 🌿 **Sustainable Farming** guidance
    - 🗣️ **Multilingual**: English, Hindi, Odia

    ### Authentication
    Use `POST /api/v1/auth/login` to get a Bearer token.
    """,
    version=settings.APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# ── Middleware ─────────────────────────────────────────────────────────
app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_allowed_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if settings.APP_ENV == "production":
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["krishimitra.ai", "*.krishimitra.ai", "localhost"]
    )


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Track request processing time."""
    start_time = time.time()
    response = await call_next(request)
    process_time = (time.time() - start_time) * 1000
    response.headers["X-Process-Time-Ms"] = f"{process_time:.2f}"
    response.headers["X-App-Version"] = settings.APP_VERSION
    return response


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Structured request logging."""
    logger.debug(f"{request.method} {request.url.path}")
    response = await call_next(request)
    logger.debug(f"{request.method} {request.url.path} → {response.status_code}")
    return response


# ── Error Handlers ─────────────────────────────────────────────────────
@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return JSONResponse(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        content={"detail": "Rate limit exceeded. Please wait before making more requests."},
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An internal server error occurred. Please try again."},
    )


# ── Routers ────────────────────────────────────────────────────────────
API_PREFIX = "/api/v1"

app.include_router(auth.router, prefix=f"{API_PREFIX}/auth", tags=["🔐 Authentication"])
app.include_router(farmers.router, prefix=f"{API_PREFIX}/farmers", tags=["👨‍🌾 Farmers"])
app.include_router(chat.router, prefix=f"{API_PREFIX}/chat", tags=["💬 AI Chat"])
app.include_router(weather.router, prefix=f"{API_PREFIX}/weather", tags=["☁️ Weather"])
app.include_router(disease.router, prefix=f"{API_PREFIX}/disease", tags=["🔬 Disease Detection"])
app.include_router(crops.router, prefix=f"{API_PREFIX}/crops", tags=["🌾 Crops"])
app.include_router(market.router, prefix=f"{API_PREFIX}/market", tags=["💰 Market Prices"])
app.include_router(schemes.router, prefix=f"{API_PREFIX}/schemes", tags=["🏛️ Government Schemes"])
app.include_router(soil.router, prefix=f"{API_PREFIX}/soil", tags=["🌍 Soil Analysis"])
app.include_router(reports.router, prefix=f"{API_PREFIX}/reports", tags=["📄 Reports"])


# ── Health & Root Endpoints ────────────────────────────────────────────
@app.get("/", tags=["Root"])
async def root():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "tagline": "Agentic Smart Farming Advisor using IBM Granite & watsonx.ai",
        "docs": "/docs",
        "status": "operational"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Comprehensive health check for all services."""
    from datetime import datetime
    from app.db.mongodb import get_database

    services = {}

    # MongoDB
    try:
        db = get_database()
        await db.command("ping")
        services["mongodb"] = "healthy"
    except Exception:
        services["mongodb"] = "unhealthy"

    # ChromaDB
    try:
        from app.services.chroma_service import chroma_service
        count = await chroma_service.get_collection_count(settings.CHROMA_COLLECTION_FARMING)
        services["chromadb"] = f"healthy ({count} docs)"
    except Exception:
        services["chromadb"] = "unhealthy"

    # watsonx.ai
    try:
        services["watsonx"] = "configured" if settings.WATSONX_API_KEY else "not_configured"
    except Exception:
        services["watsonx"] = "error"

    overall = "healthy" if all(v.startswith("healthy") or v.startswith("config") for v in services.values()) else "degraded"

    return {
        "status": overall,
        "version": settings.APP_VERSION,
        "services": services,
        "timestamp": datetime.utcnow().isoformat(),
        "agents": 13,
        "rag_enabled": True,
    }
