"""
KrishiMitra AI - MongoDB Database Layer
Supports: MongoDB Atlas, local MongoDB, and in-memory (mongomock) fallback
"""
import certifi
from typing import Any, Optional
from loguru import logger
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ASCENDING, DESCENDING, TEXT, IndexModel
from app.core.config import settings

_client = None
_db     = None
_is_mock = False


async def connect_to_mongo():
    """Connect to MongoDB — Atlas, local, or in-memory fallback."""
    global _client, _db, _is_mock
    url      = settings.MONGODB_URL
    is_atlas = "mongodb+srv://" in url

    # ── Try real MongoDB first ──────────────────────────────
    try:
        from motor.motor_asyncio import AsyncIOMotorClient
        kwargs = dict(serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=10000)
        if is_atlas:
            kwargs["tls"]      = True
            kwargs["tlsCAFile"] = certifi.where()
        else:
            kwargs["maxPoolSize"] = settings.MONGODB_MAX_POOL_SIZE
        _client = AsyncIOMotorClient(url, **kwargs)
        _db     = _client[settings.MONGODB_DB_NAME]
        await _client.admin.command("ping")
        logger.success(f"{'MongoDB Atlas' if is_atlas else 'MongoDB'} connected ✅")
        await _create_indexes()
        return
    except Exception as e:
        logger.warning(f"MongoDB unreachable ({e.__class__.__name__}) — using in-memory DB")

    # ── Fallback: in-memory mongomock ───────────────────────
    try:
        from mongomock_motor import AsyncMongoMockClient
        _client  = AsyncMongoMockClient()
        _db      = _client[settings.MONGODB_DB_NAME]
        _is_mock = True
        logger.warning("⚠️  Running with IN-MEMORY database (data resets on restart)")
        logger.warning("    To persist: whitelist IP 49.42.229.97 in MongoDB Atlas Network Access")
    except Exception as e2:
        logger.error(f"Could not start in-memory DB either: {e2}")


async def close_mongo_connection():
    """Close MongoDB connection pool."""
    global _client
    if _client:
        _client.close()
        logger.info("MongoDB connection closed")


def get_database() -> Optional[AsyncIOMotorDatabase]:
    """Return the active database instance."""
    return _db


# ── Collections ───────────────────────────────────────────────────────
def get_collection(name: str) -> Any:
    if _db is None:
        raise RuntimeError("Database is not connected")
    return _db[name]


# Collection names
class Collections:
    FARMERS = "farmers"
    CROPS = "crops"
    DISEASES = "diseases"
    SCHEMES = "government_schemes"
    WEATHER_CACHE = "weather_cache"
    MARKET_PRICES = "market_prices"
    CHAT_HISTORY = "chat_history"
    SOIL_RECORDS = "soil_records"
    PEST_RECORDS = "pest_records"
    IRRIGATION_PLANS = "irrigation_plans"
    REPORTS = "reports"
    USERS = "users"
    SESSIONS = "sessions"
    AGENT_LOGS = "agent_logs"


async def _create_indexes():
    """Create MongoDB indexes for performance."""
    db = _db

    # Farmers/Users
    await db[Collections.FARMERS].create_indexes([
        IndexModel([("email", ASCENDING)], unique=True),
        IndexModel([("phone", ASCENDING)], unique=True, sparse=True),
        IndexModel([("location.state", ASCENDING)]),
        IndexModel([("location.district", ASCENDING)]),
        IndexModel([("created_at", DESCENDING)]),
    ])

    # Chat History
    await db[Collections.CHAT_HISTORY].create_indexes([
        IndexModel([("farmer_id", ASCENDING)]),
        IndexModel([("session_id", ASCENDING)]),
        IndexModel([("created_at", DESCENDING)]),
    ])

    # Market Prices
    await db[Collections.MARKET_PRICES].create_indexes([
        IndexModel([("crop", ASCENDING), ("market", ASCENDING)]),
        IndexModel([("state", ASCENDING)]),
        IndexModel([("date", DESCENDING)]),
        IndexModel([("crop", TEXT)]),
    ])

    # Weather Cache
    await db[Collections.WEATHER_CACHE].create_indexes([
        IndexModel([("location", ASCENDING)], unique=True),
        IndexModel([("expires_at", ASCENDING)], expireAfterSeconds=0),  # TTL index
    ])

    # Diseases
    await db[Collections.DISEASES].create_indexes([
        IndexModel([("crop", ASCENDING)]),
        IndexModel([("name", TEXT)]),
    ])

    # Government Schemes
    await db[Collections.SCHEMES].create_indexes([
        IndexModel([("name", TEXT), ("description", TEXT)]),
        IndexModel([("state", ASCENDING)]),
        IndexModel([("category", ASCENDING)]),
    ])

    # Soil Records
    await db[Collections.SOIL_RECORDS].create_indexes([
        IndexModel([("farmer_id", ASCENDING)]),
        IndexModel([("created_at", DESCENDING)]),
    ])

    # Agent Logs
    await db[Collections.AGENT_LOGS].create_indexes([
        IndexModel([("farmer_id", ASCENDING)]),
        IndexModel([("agent_name", ASCENDING)]),
        IndexModel([("created_at", DESCENDING)]),
        IndexModel([("created_at", ASCENDING)], expireAfterSeconds=2592000),  # 30-day TTL
    ])

    logger.success("MongoDB indexes created")
