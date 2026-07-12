"""
KrishiMitra AI - Application Configuration
Centralized settings management using Pydantic Settings
"""
from functools import lru_cache
from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=["../.env", ".env"],   # look in project root first, then backend/
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # ── Application ──────────────────────────────────────────
    APP_NAME: str = "KrishiMitra AI"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "development"
    DEBUG: bool = False

    @field_validator("DEBUG", mode="before")
    @classmethod
    def parse_debug(cls, v):
        if isinstance(v, str):
            return v.lower() in ("true", "1", "yes")
        return bool(v)
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:5173"

    @field_validator("ALLOWED_ORIGINS", mode="before")
    @classmethod
    def parse_origins(cls, v):
        if isinstance(v, str):
            return v
        return ",".join(v)

    def get_allowed_origins(self) -> List[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",")]

    # ── IBM watsonx.ai ────────────────────────────────────────
    WATSONX_API_KEY: str = ""
    WATSONX_PROJECT_ID: str = ""
    WATSONX_URL: str = "https://us-south.ml.cloud.ibm.com"
    WATSONX_MODEL_ID: str = "ibm/granite-4-8b-instruct"
    WATSONX_EMBEDDING_MODEL: str = "ibm/slate-125m-english-rtrvr"
    WATSONX_MAX_TOKENS: int = 2048
    WATSONX_TEMPERATURE: float = 0.7
    WATSONX_TOP_P: float = 0.9
    WATSONX_TOP_K: int = 50
    WATSONX_MIN_NEW_TOKENS: int = 1
    WATSONX_REPETITION_PENALTY: float = 1.1

    # ── MongoDB ───────────────────────────────────────────────
    MONGODB_URL: str = "mongodb://localhost:27017"
    MONGODB_DB_NAME: str = "krishimitra"
    MONGODB_MIN_POOL_SIZE: int = 5
    MONGODB_MAX_POOL_SIZE: int = 50

    # ── Redis ─────────────────────────────────────────────────
    REDIS_URL: str = "redis://localhost:6379"
    REDIS_TTL: int = 3600

    # ── ChromaDB ──────────────────────────────────────────────
    CHROMA_HOST: str = "localhost"
    CHROMA_PORT: int = 8001
    CHROMA_COLLECTION_FARMING: str = "farming_knowledge"
    CHROMA_COLLECTION_SCHEMES: str = "government_schemes"
    CHROMA_COLLECTION_DISEASE: str = "crop_diseases"
    CHROMA_COLLECTION_MARKET: str = "market_data"

    # ── JWT Authentication ────────────────────────────────────
    JWT_SECRET_KEY: str = "jwt-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # ── Weather API ───────────────────────────────────────────
    OPENWEATHER_API_KEY: str = ""
    WEATHER_CACHE_TTL: int = 1800

    # ── LangFlow ──────────────────────────────────────────────
    LANGFLOW_HOST: str = "http://localhost:7860"
    LANGFLOW_API_KEY: str = ""

    # ── IBM Cloud Object Storage ──────────────────────────────
    IBM_COS_ENDPOINT: str = ""
    IBM_COS_API_KEY: str = ""
    IBM_COS_INSTANCE_CRN: str = ""
    IBM_COS_BUCKET: str = "krishimitra-uploads"

    # ── Monitoring ────────────────────────────────────────────
    SENTRY_DSN: Optional[str] = None

    # ── Rate Limiting ─────────────────────────────────────────
    RATE_LIMIT_PER_MINUTE: int = 100
    RATE_LIMIT_BURST: int = 20

    # ── File Upload ───────────────────────────────────────────
    MAX_UPLOAD_SIZE_MB: int = 10
    ALLOWED_IMAGE_TYPES: str = "image/jpeg,image/png,image/webp"

    def get_allowed_image_types(self) -> List[str]:
        return [t.strip() for t in self.ALLOWED_IMAGE_TYPES.split(",")]

    # ── Admin ─────────────────────────────────────────────────
    ADMIN_EMAIL: str = "admin@krishimitra.ai"
    ADMIN_PASSWORD: str = "Admin@123!"


@lru_cache()
def get_settings() -> Settings:
    """Cached settings instance — call once per process."""
    return Settings()


settings = get_settings()
