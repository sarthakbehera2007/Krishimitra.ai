"""
KrishiMitra AI - Remaining API Routes
Farmers, Weather, Disease, Crops, Market, Schemes, Soil, Reports
"""
import base64
import io
import uuid
from datetime import datetime
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query, status
from bson import ObjectId
from loguru import logger

from app.core.security import get_current_user_id, require_role
from app.agents.orchestrator import orchestrator
from app.db.mongodb import get_collection, Collections
from app.models.schemas import (
    FarmerUpdate, FarmerResponse, WeatherData, DiseaseDetectionResponse,
    CropRecommendationRequest, CropRecommendationResponse,
    FertilizerRequest, FertilizerRecommendation,
    MarketPriceRequest, MarketPrice,
    SchemeEligibilityRequest, GovernmentScheme,
    SoilAnalysisRequest, SoilAnalysisResponse,
    IrrigationPlanRequest, IrrigationSchedule,
)

# ═══════════════════════════════════════════════════════════════
# FARMERS ROUTER
# ═══════════════════════════════════════════════════════════════
router_farmers = APIRouter()

@router_farmers.get("/profile", summary="Get farmer profile")
async def get_farmer_profile(farmer_id: str = Depends(get_current_user_id)):
    col = get_collection(Collections.FARMERS)
    farmer = await col.find_one({"_id": ObjectId(farmer_id)})
    if not farmer:
        raise HTTPException(status_code=404, detail="Farmer not found")
    farmer["id"] = str(farmer["_id"])
    return {k: v for k, v in farmer.items() if k not in ("_id", "password_hash")}


@router_farmers.put("/profile", summary="Update farmer profile")
async def update_farmer_profile(
    updates: FarmerUpdate,
    farmer_id: str = Depends(get_current_user_id)
):
    col = get_collection(Collections.FARMERS)
    update_data = {k: v for k, v in updates.model_dump().items() if v is not None}
    update_data["updated_at"] = datetime.utcnow()
    await col.update_one({"_id": ObjectId(farmer_id)}, {"$set": update_data})
    farmer = await col.find_one({"_id": ObjectId(farmer_id)})
    farmer["id"] = str(farmer["_id"])
    return {k: v for k, v in farmer.items() if k not in ("_id", "password_hash")}


@router_farmers.get("/dashboard", summary="Get personalized dashboard insights")
async def get_dashboard(farmer_id: str = Depends(get_current_user_id)):
    """Get weather, market prices, scheme eligibility for dashboard."""
    col = get_collection(Collections.FARMERS)
    farmer = await col.find_one({"_id": ObjectId(farmer_id)})
    insights = await orchestrator.get_dashboard_insights(farmer or {})
    return insights


@router_farmers.get("/analytics", summary="Get farmer analytics")
async def get_analytics(farmer_id: str = Depends(get_current_user_id)):
    """Farming analytics - chat history, queries by type, etc."""
    chat_col = get_collection(Collections.CHAT_HISTORY)
    agent_col = get_collection(Collections.AGENT_LOGS)

    # Total messages
    total_chats = await chat_col.count_documents({"farmer_id": farmer_id})

    # Agent usage distribution
    pipeline = [
        {"$match": {"farmer_id": farmer_id}},
        {"$group": {"_id": "$agent_name", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]
    agent_usage = await agent_col.aggregate(pipeline).to_list(20)

    return {
        "total_chats": total_chats,
        "agent_usage": [{"agent": a["_id"], "count": a["count"]} for a in agent_usage],
        "member_since": None,
    }


# Expose as `router`
farmers = router_farmers
router = router_farmers  # alias


# ═══════════════════════════════════════════════════════════════
# WEATHER ROUTER
# ═══════════════════════════════════════════════════════════════
weather_router = APIRouter()

@weather_router.get("/current", summary="Get current weather with farming advisory")
async def get_weather(
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    location: str = "Delhi",
    farmer_id: str = Depends(get_current_user_id),
):
    col = get_collection(Collections.FARMERS)
    farmer = await col.find_one({"_id": ObjectId(farmer_id)})
    ctx = {"latitude": latitude, "longitude": longitude, "location": location}
    from app.agents.weather_intelligence_agent import WeatherIntelligenceAgent
    agent = WeatherIntelligenceAgent()
    result = await agent.process("Current weather and farming advisory", farmer, ctx)
    return result


@weather_router.get("/forecast", summary="7-day weather forecast with crop advisories")
async def get_forecast(
    location: str = "Delhi",
    crop: Optional[str] = None,
    farmer_id: str = Depends(get_current_user_id),
):
    ctx = {"location": location}
    if crop:
        ctx["crop"] = crop
    col = get_collection(Collections.FARMERS)
    farmer = await col.find_one({"_id": ObjectId(farmer_id)})
    from app.agents.weather_intelligence_agent import WeatherIntelligenceAgent
    agent = WeatherIntelligenceAgent()
    result = await agent.process(f"7-day weather forecast for {crop or 'my crops'}", farmer, ctx)
    return result


# ═══════════════════════════════════════════════════════════════
# DISEASE ROUTER
# ═══════════════════════════════════════════════════════════════
disease_router = APIRouter()

@disease_router.post("/detect", summary="Detect crop disease from uploaded image")
async def detect_disease(
    crop_name: str = Query(..., description="Name of the crop (e.g., rice, wheat, tomato)"),
    image: UploadFile = File(..., description="Plant image (JPEG/PNG, max 10MB)"),
    farmer_id: str = Depends(get_current_user_id),
):
    """
    Upload a plant photo to get AI-powered disease diagnosis.
    Returns disease name, severity, treatment plan (chemical + organic),
    and estimated yield loss.
    """
    # Validate image
    if image.content_type not in ["image/jpeg", "image/png", "image/webp"]:
        raise HTTPException(status_code=400, detail="Only JPEG/PNG/WebP images supported")

    content = await image.read()
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Image must be under 10MB")

    # Convert to base64
    image_b64 = base64.b64encode(content).decode("utf-8")

    col = get_collection(Collections.FARMERS)
    farmer = await col.find_one({"_id": ObjectId(farmer_id)})

    from app.agents.plant_disease_agent import PlantDiseaseAgent
    agent = PlantDiseaseAgent()
    result = await agent.process(
        f"Diagnose disease in {crop_name}",
        farmer,
        {"image_base64": image_b64, "crop_name": crop_name},
    )
    return result


@disease_router.post("/symptoms", summary="Diagnose disease from symptom description")
async def diagnose_symptoms(
    body: dict,
    farmer_id: str = Depends(get_current_user_id),
):
    """Diagnose crop disease from text description of symptoms."""
    symptoms = body.get("symptoms", "")
    crop = body.get("crop_name", "unknown crop")
    if not symptoms:
        raise HTTPException(status_code=400, detail="symptoms field required")

    col = get_collection(Collections.FARMERS)
    farmer = await col.find_one({"_id": ObjectId(farmer_id)})

    from app.agents.plant_disease_agent import PlantDiseaseAgent
    agent = PlantDiseaseAgent()
    result = await agent.process(symptoms, farmer, {"crop_name": crop})
    return result


# ═══════════════════════════════════════════════════════════════
# CROPS ROUTER
# ═══════════════════════════════════════════════════════════════
crops_router = APIRouter()

@crops_router.post("/recommend", summary="Get personalized crop recommendations")
async def recommend_crops(
    request: CropRecommendationRequest,
    farmer_id: str = Depends(get_current_user_id),
):
    col = get_collection(Collections.FARMERS)
    farmer = await col.find_one({"_id": ObjectId(farmer_id)})
    from app.agents.crop_recommendation_agent import CropRecommendationAgent
    agent = CropRecommendationAgent()
    result = await agent.process(
        f"Recommend crops for {request.season} season",
        farmer,
        request.model_dump(),
    )
    return result


@crops_router.post("/fertilizer", summary="Get fertilizer recommendation")
async def get_fertilizer(
    request: FertilizerRequest,
    farmer_id: str = Depends(get_current_user_id),
):
    col = get_collection(Collections.FARMERS)
    farmer = await col.find_one({"_id": ObjectId(farmer_id)})
    from app.agents.other_agents import FertilizerAdvisorAgent
    agent = FertilizerAdvisorAgent()
    result = await agent.process(
        f"Fertilizer recommendation for {request.crop}",
        farmer,
        request.model_dump(),
    )
    return result


@crops_router.post("/irrigation", summary="Get irrigation schedule")
async def get_irrigation(
    request: IrrigationPlanRequest,
    farmer_id: str = Depends(get_current_user_id),
):
    col = get_collection(Collections.FARMERS)
    farmer = await col.find_one({"_id": ObjectId(farmer_id)})
    from app.agents.other_agents import IrrigationAgent
    agent = IrrigationAgent()
    result = await agent.process(
        f"Irrigation plan for {request.crop}",
        farmer,
        request.model_dump(),
    )
    return result


# ═══════════════════════════════════════════════════════════════
# MARKET ROUTER
# ═══════════════════════════════════════════════════════════════
market_router = APIRouter()

@market_router.get("/prices", summary="Get mandi prices for a crop")
async def get_market_prices(
    crop: str = Query(..., description="Crop name (e.g., wheat, rice, tomato)"),
    state: Optional[str] = None,
    farmer_id: str = Depends(get_current_user_id),
):
    col = get_collection(Collections.FARMERS)
    farmer = await col.find_one({"_id": ObjectId(farmer_id)})
    from app.agents.market_price_agent import MarketPriceAgent
    agent = MarketPriceAgent()
    result = await agent.process(
        f"Current price for {crop}",
        farmer,
        {"crop": crop, "state": state},
    )
    return result


@market_router.get("/msp", summary="Get MSP rates for all crops 2024-25")
async def get_msp(farmer_id: str = Depends(get_current_user_id)):
    from app.agents.market_price_agent import MSP_2024_25
    return {
        "year": "2024-25",
        "currency": "INR/quintal",
        "msp": MSP_2024_25,
        "source": "Government of India, Cabinet Committee on Economic Affairs",
    }


# ═══════════════════════════════════════════════════════════════
# SCHEMES ROUTER
# ═══════════════════════════════════════════════════════════════
schemes_router = APIRouter()

@schemes_router.get("/", summary="Get all government schemes")
async def get_schemes(
    category: Optional[str] = None,
    farmer_id: str = Depends(get_current_user_id),
):
    from app.agents.government_scheme_agent import GOVERNMENT_SCHEMES
    schemes = GOVERNMENT_SCHEMES
    if category:
        schemes = [s for s in schemes if s.get("category") == category]
    return {"schemes": schemes, "total": len(schemes)}


@schemes_router.post("/eligibility", summary="Check eligibility for government schemes")
async def check_eligibility(
    request: SchemeEligibilityRequest,
    farmer_id: str = Depends(get_current_user_id),
):
    col = get_collection(Collections.FARMERS)
    farmer = await col.find_one({"_id": ObjectId(farmer_id)})
    from app.agents.government_scheme_agent import GovernmentSchemeAgent
    agent = GovernmentSchemeAgent()
    result = await agent.process(
        "Which schemes am I eligible for?",
        farmer,
        request.model_dump(),
    )
    return result


# ═══════════════════════════════════════════════════════════════
# SOIL ROUTER
# ═══════════════════════════════════════════════════════════════
soil_router = APIRouter()

@soil_router.post("/analyze", summary="Analyze soil health card data")
async def analyze_soil(
    request: SoilAnalysisRequest,
    farmer_id: str = Depends(get_current_user_id),
):
    col = get_collection(Collections.FARMERS)
    farmer = await col.find_one({"_id": ObjectId(farmer_id)})
    from app.agents.other_agents import SoilAnalysisAgent
    agent = SoilAnalysisAgent()
    result = await agent.process("Analyze my soil health", farmer, request.model_dump())

    # Save to history
    soil_col = get_collection(Collections.SOIL_RECORDS)
    await soil_col.insert_one({
        "farmer_id": farmer_id,
        "analysis": request.model_dump(),
        "result": result,
        "created_at": datetime.utcnow(),
    })
    return result


@soil_router.get("/history", summary="Get soil analysis history")
async def get_soil_history(farmer_id: str = Depends(get_current_user_id)):
    soil_col = get_collection(Collections.SOIL_RECORDS)
    records = await soil_col.find(
        {"farmer_id": farmer_id},
        sort=[("created_at", -1)],
    ).limit(10).to_list(10)
    return {"records": [
        {**r, "_id": str(r["_id"])} for r in records
    ]}


# ═══════════════════════════════════════════════════════════════
# REPORTS ROUTER
# ═══════════════════════════════════════════════════════════════
reports_router = APIRouter()

@reports_router.post("/generate", summary="Generate PDF farm report")
async def generate_report(
    report_type: str = Query(..., description="Report type: full | soil | crop | market"),
    farmer_id: str = Depends(get_current_user_id),
):
    """Generate a comprehensive farm report as PDF."""
    col = get_collection(Collections.FARMERS)
    farmer = await col.find_one({"_id": ObjectId(farmer_id)})

    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib.styles import getSampleStyleSheet
        import io as io_module
        from fastapi.responses import StreamingResponse

        buffer = io_module.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []

        # Title
        story.append(Paragraph(f"KrishiMitra AI — Farm Report", styles["Title"]))
        story.append(Paragraph(f"Farmer: {farmer.get('name', 'N/A')}", styles["Heading2"]))
        story.append(Paragraph(f"Generated: {datetime.utcnow().strftime('%d %b %Y')}", styles["Normal"]))
        story.append(Spacer(1, 20))

        # Profile Table
        profile_data = [
            ["Field", "Value"],
            ["Location", f"{farmer.get('location', {}).get('district', 'N/A')}, {farmer.get('location', {}).get('state', 'N/A')}"],
            ["Total Land", f"{farmer.get('total_land_hectares', 'N/A')} hectares"],
            ["Practice", farmer.get("farming_practice", "N/A").title()],
        ]
        table = Table(profile_data, colWidths=[200, 300])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.green),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ]))
        story.append(table)
        story.append(Spacer(1, 20))
        story.append(Paragraph("Report generated by KrishiMitra AI powered by IBM Granite 4.0", styles["Normal"]))

        doc.build(story)
        buffer.seek(0)

        return StreamingResponse(
            buffer,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=krishimitra_report_{farmer_id[:8]}.pdf"}
        )
    except ImportError:
        return {"message": "PDF generation not available. Install reportlab.", "report_type": report_type}


# ── Create individual routers ──────────────────────────────────────────
# These need to be imported in main.py
from fastapi import APIRouter as _APIRouter

farmers_router = router_farmers
weather = weather_router
disease = disease_router
crops = crops_router
market = market_router
schemes = schemes_router
soil = soil_router
reports = reports_router
