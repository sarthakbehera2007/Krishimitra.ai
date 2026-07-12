"""
KrishiMitra AI - Pydantic Models (MongoDB Schemas)
All data models for the application
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, EmailStr, field_validator
from enum import Enum
import re


# ── Enumerations ──────────────────────────────────────────────────────
class UserRole(str, Enum):
    FARMER = "farmer"
    EXPERT = "expert"
    ADMIN = "admin"


class Language(str, Enum):
    ENGLISH = "en"
    HINDI = "hi"
    ODIA = "od"


class SoilType(str, Enum):
    ALLUVIAL = "alluvial"
    BLACK = "black"
    RED = "red"
    LATERITE = "laterite"
    DESERT = "desert"
    MOUNTAIN = "mountain"
    SALINE = "saline"
    PEATY = "peaty"


class IrrigationType(str, Enum):
    DRIP = "drip"
    SPRINKLER = "sprinkler"
    FLOOD = "flood"
    FURROW = "furrow"
    RAIN_FED = "rain_fed"


class FarmingPractice(str, Enum):
    CONVENTIONAL = "conventional"
    ORGANIC = "organic"
    INTEGRATED = "integrated"
    PRECISION = "precision"


# ── Sub-Models ────────────────────────────────────────────────────────
class GeoLocation(BaseModel):
    latitude: float
    longitude: float
    state: str
    district: str
    village: Optional[str] = None
    pincode: Optional[str] = None


class SoilProfile(BaseModel):
    type: SoilType = SoilType.ALLUVIAL
    ph: Optional[float] = None           # 0-14
    nitrogen_kg_ha: Optional[float] = None
    phosphorus_kg_ha: Optional[float] = None
    potassium_kg_ha: Optional[float] = None
    organic_carbon_percent: Optional[float] = None
    soil_moisture_percent: Optional[float] = None
    last_tested: Optional[datetime] = None
    health_card_id: Optional[str] = None


class FarmPlot(BaseModel):
    plot_id: str
    area_hectares: float
    soil: Optional[SoilProfile] = None
    current_crop: Optional[str] = None
    irrigation_type: IrrigationType = IrrigationType.RAIN_FED
    crop_history: List[str] = Field(default_factory=list)


# ── Farmer Models ─────────────────────────────────────────────────────
class FarmerCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    phone: str = Field(..., pattern=r"^[6-9]\d{9}$")
    password: Optional[str] = Field(default=None, min_length=8)
    firebase_uid: Optional[str] = None
    google_id: Optional[str] = None
    provider: Optional[str] = None
    preferred_language: Language = Language.ENGLISH
    location: GeoLocation
    total_land_hectares: float = Field(..., gt=0)
    farming_practice: FarmingPractice = FarmingPractice.CONVENTIONAL
    plots: List[FarmPlot] = Field(default_factory=list)

    @field_validator("password")
    @classmethod
    def validate_password(cls, v):
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r"\d", v):
            raise ValueError("Password must contain at least one digit")
        return v


class FarmerResponse(BaseModel):
    id: str
    name: str
    email: str
    phone: Optional[str] = None
    role: UserRole
    preferred_language: Language
    location: GeoLocation
    total_land_hectares: float
    farming_practice: FarmingPractice
    plots: List[FarmPlot] = []
    profile_complete: bool = False
    created_at: datetime
    updated_at: datetime


class FarmerUpdate(BaseModel):
    name: Optional[str] = None
    preferred_language: Optional[Language] = None
    total_land_hectares: Optional[float] = None
    farming_practice: Optional[FarmingPractice] = None
    plots: Optional[List[FarmPlot]] = None


# ── Auth Models ───────────────────────────────────────────────────────
class LoginRequest(BaseModel):
    email: EmailStr
    password: Optional[str] = None
    firebase_uid: Optional[str] = None
    google_id: Optional[str] = None
    provider: Optional[str] = None


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    farmer: FarmerResponse


class RefreshRequest(BaseModel):
    refresh_token: str


# ── Chat Models ───────────────────────────────────────────────────────
class ChatMessage(BaseModel):
    role: str  # "user" | "assistant" | "system"
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    agent_used: Optional[str] = None
    sources: Optional[List[str]] = None


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: Optional[str] = None
    language: Language = Language.ENGLISH
    include_history: bool = True
    context: Optional[Dict[str, Any]] = None


class ChatResponse(BaseModel):
    session_id: str
    message: str
    agent_used: str
    sources: List[str] = []
    confidence: float = 0.0
    language: Language
    follow_up_questions: List[str] = []
    processing_time_ms: int = 0


# ── Disease Detection ─────────────────────────────────────────────────
class DiseaseDetectionResponse(BaseModel):
    disease_name: str
    confidence: float
    severity: str  # "low" | "medium" | "high" | "critical"
    crop_name: str
    symptoms: List[str]
    treatment: Dict[str, Any]
    prevention: List[str]
    organic_treatment: List[str]
    chemical_treatment: List[str]
    estimated_yield_loss: Optional[str] = None
    sources: List[str] = []


# ── Weather Models ────────────────────────────────────────────────────
class WeatherData(BaseModel):
    location: str
    temperature_c: float
    feels_like_c: float
    humidity_percent: float
    wind_speed_kmh: float
    wind_direction: str
    rainfall_mm: Optional[float] = 0.0
    description: str
    uv_index: Optional[float] = None
    visibility_km: Optional[float] = None
    pressure_hpa: Optional[float] = None
    forecast_7days: List[Dict[str, Any]] = []
    farming_advisory: Optional[str] = None
    alerts: List[str] = []


# ── Crop Recommendation ───────────────────────────────────────────────
class CropRecommendationRequest(BaseModel):
    soil_type: SoilType
    soil_ph: float = Field(..., ge=0, le=14)
    nitrogen_kg_ha: float
    phosphorus_kg_ha: float
    potassium_kg_ha: float
    rainfall_mm: float
    temperature_c: float
    season: str  # "kharif" | "rabi" | "zaid"
    irrigation_available: bool = False
    farmer_id: Optional[str] = None


class CropRecommendation(BaseModel):
    crop_name: str
    suitability_score: float  # 0-100
    expected_yield_quintals_ha: float
    duration_days: int
    water_requirement_mm: str
    market_price_range: str
    profit_estimate_inr_ha: Optional[float] = None
    risk_factors: List[str] = []
    cultivation_tips: List[str] = []


class CropRecommendationResponse(BaseModel):
    recommendations: List[CropRecommendation]
    best_crop: str
    reasoning: str
    market_outlook: Optional[str] = None
    government_schemes: List[str] = []


# ── Fertilizer Models ─────────────────────────────────────────────────
class FertilizerRequest(BaseModel):
    crop: str
    soil_ph: float
    nitrogen_kg_ha: Optional[float] = None
    phosphorus_kg_ha: Optional[float] = None
    potassium_kg_ha: Optional[float] = None
    area_hectares: float = 1.0
    farming_practice: FarmingPractice = FarmingPractice.CONVENTIONAL


class FertilizerRecommendation(BaseModel):
    crop: str
    area_hectares: float
    schedule: List[Dict[str, Any]]
    total_cost_inr: float
    organic_alternatives: List[str]
    application_tips: List[str]
    warning: Optional[str] = None


# ── Market Price Models ───────────────────────────────────────────────
class MarketPriceRequest(BaseModel):
    crop: str
    state: Optional[str] = None
    district: Optional[str] = None


class MarketPrice(BaseModel):
    crop: str
    market: str
    state: str
    min_price_inr_quintal: float
    max_price_inr_quintal: float
    modal_price_inr_quintal: float
    msp_inr_quintal: Optional[float] = None
    arrival_tonnes: Optional[float] = None
    date: datetime
    trend: str  # "rising" | "falling" | "stable"
    prediction_next_7days: Optional[str] = None


# ── Government Scheme Models ──────────────────────────────────────────
class SchemeEligibilityRequest(BaseModel):
    farmer_id: Optional[str] = None
    land_hectares: float
    annual_income_inr: Optional[float] = None
    state: str
    category: Optional[str] = None  # "SC" | "ST" | "OBC" | "General"
    has_kisan_card: bool = False


class GovernmentScheme(BaseModel):
    scheme_id: str
    name: str
    ministry: str
    description: str
    benefits: List[str]
    eligibility: List[str]
    documents_required: List[str]
    application_process: str
    official_website: str
    helpline: Optional[str] = None
    last_date: Optional[datetime] = None
    is_eligible: Optional[bool] = None
    eligibility_reason: Optional[str] = None


# ── Soil Analysis ─────────────────────────────────────────────────────
class SoilAnalysisRequest(BaseModel):
    ph: float = Field(..., ge=0, le=14)
    nitrogen_kg_ha: float
    phosphorus_kg_ha: float
    potassium_kg_ha: float
    organic_carbon_percent: float
    soil_type: SoilType
    location_state: str


class SoilAnalysisResponse(BaseModel):
    health_score: float  # 0-100
    ph_status: str
    nitrogen_status: str
    phosphorus_status: str
    potassium_status: str
    overall_assessment: str
    recommendations: List[str]
    amendment_suggestions: List[str]
    suitable_crops: List[str]


# ── Irrigation Plan ───────────────────────────────────────────────────
class IrrigationPlanRequest(BaseModel):
    crop: str
    area_hectares: float
    soil_type: SoilType
    irrigation_type: IrrigationType
    rainfall_mm_last_week: float
    growth_stage: str  # "germination" | "vegetative" | "flowering" | "maturity"
    temperature_c: float


class IrrigationSchedule(BaseModel):
    crop: str
    irrigation_type: IrrigationType
    next_irrigation_date: str
    water_quantity_liters_ha: float
    frequency_days: int
    schedule: List[Dict[str, Any]]
    water_saving_tips: List[str]
    efficiency_score: float


# ── Agent Response ────────────────────────────────────────────────────
class AgentResponse(BaseModel):
    agent_name: str
    intent: str
    response: str
    data: Optional[Dict[str, Any]] = None
    confidence: float = 0.8
    sources: List[str] = []
    follow_up_questions: List[str] = []
    processing_time_ms: int = 0


# ── Pagination ────────────────────────────────────────────────────────
class PaginatedResponse(BaseModel):
    items: List[Any]
    total: int
    page: int
    page_size: int
    total_pages: int


# ── Health Check ──────────────────────────────────────────────────────
class HealthResponse(BaseModel):
    status: str
    version: str
    services: Dict[str, str]
    timestamp: datetime
