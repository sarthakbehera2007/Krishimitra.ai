"""
KrishiMitra AI - Agent 5: Crop Recommendation Agent
Personalized crop selection using soil, weather, and farmer profile
"""
import json
import time
from typing import Any, Dict, List, Optional
from loguru import logger
from app.agents.base_agent import BaseAgent
from app.services.watsonx_service import watsonx_service
from app.services.chroma_service import chroma_service
from app.core.config import settings


class CropRecommendationAgent(BaseAgent):
    """
    Recommends optimal crops based on soil parameters, weather,
    farmer location, season, and market demand.
    """

    # Crop database with requirements
    CROP_DATABASE = {
        "rice": {"seasons": ["kharif"], "water": "high", "temp_range": [20, 35], "ph_range": [5.5, 7.0]},
        "wheat": {"seasons": ["rabi"], "water": "medium", "temp_range": [10, 25], "ph_range": [6.0, 7.5]},
        "maize": {"seasons": ["kharif", "rabi", "zaid"], "water": "medium", "temp_range": [18, 35], "ph_range": [5.8, 7.5]},
        "sugarcane": {"seasons": ["all"], "water": "very_high", "temp_range": [20, 40], "ph_range": [6.0, 8.0]},
        "cotton": {"seasons": ["kharif"], "water": "medium", "temp_range": [21, 35], "ph_range": [5.8, 8.0]},
        "soybean": {"seasons": ["kharif"], "water": "medium", "temp_range": [20, 30], "ph_range": [6.0, 7.5]},
        "groundnut": {"seasons": ["kharif", "rabi"], "water": "medium", "temp_range": [20, 35], "ph_range": [6.0, 7.0]},
        "tomato": {"seasons": ["rabi", "zaid"], "water": "medium", "temp_range": [15, 30], "ph_range": [5.5, 7.0]},
        "onion": {"seasons": ["rabi"], "water": "medium", "temp_range": [13, 24], "ph_range": [6.0, 7.5]},
        "potato": {"seasons": ["rabi"], "water": "medium", "temp_range": [10, 25], "ph_range": [5.5, 6.5]},
        "chickpea": {"seasons": ["rabi"], "water": "low", "temp_range": [10, 30], "ph_range": [6.0, 8.0]},
        "mustard": {"seasons": ["rabi"], "water": "low", "temp_range": [5, 25], "ph_range": [6.0, 7.5]},
        "turmeric": {"seasons": ["kharif"], "water": "medium", "temp_range": [20, 30], "ph_range": [5.5, 7.0]},
        "banana": {"seasons": ["all"], "water": "high", "temp_range": [15, 35], "ph_range": [6.0, 7.5]},
    }

    def __init__(self):
        super().__init__(
            agent_name="crop_recommendation",
            agent_description="Recommends optimal crops based on soil, weather, and farmer profile",
        )

    async def process(
        self,
        query: str,
        farmer_profile: Optional[Dict] = None,
        context: Optional[Dict] = None,
        language: str = "en",
    ) -> Dict[str, Any]:
        start = time.time()

        # Extract parameters from context
        params = context or {}
        soil_type = params.get("soil_type", "alluvial")
        soil_ph = params.get("soil_ph", 7.0)
        nitrogen = params.get("nitrogen_kg_ha", 240)
        phosphorus = params.get("phosphorus_kg_ha", 25)
        potassium = params.get("potassium_kg_ha", 205)
        rainfall = params.get("rainfall_mm", 800)
        temperature = params.get("temperature_c", 28)
        season = params.get("season", "kharif")
        irrigation = params.get("irrigation_available", False)

        # Get farmer location context
        farmer_state = "India"
        farmer_district = "Unknown"
        if farmer_profile:
            location = farmer_profile.get("location", {})
            farmer_state = location.get("state", "India")
            farmer_district = location.get("district", "Unknown")

        # Retrieve RAG context for crop recommendations
        rag_query = f"crop recommendation {season} season {soil_type} soil {farmer_state}"
        rag_context = await chroma_service.get_farming_context(rag_query, n_results=5)

        # Build comprehensive prompt
        prompt = f"""You are an expert Indian agronomist. Recommend the TOP 5 crops for this farmer.

FARMER'S CONDITIONS:
- Location: {farmer_district}, {farmer_state}
- Season: {season.upper()}
- Soil Type: {soil_type}
- Soil pH: {soil_ph}
- Nitrogen (N): {nitrogen} kg/ha
- Phosphorus (P): {phosphorus} kg/ha
- Potassium (K): {potassium} kg/ha
- Annual Rainfall: {rainfall} mm
- Temperature: {temperature}°C
- Irrigation Available: {"Yes" if irrigation else "No"}

KNOWLEDGE BASE:
{rag_context}

QUERY: {query}

Respond in JSON format:
{{
  "top_crops": [
    {{
      "rank": 1,
      "crop_name": "Rice",
      "hindi_name": "धान",
      "suitability_score": 92,
      "expected_yield_quintals_ha": 45,
      "duration_days": 120,
      "water_requirement": "High (1200-1500mm)",
      "profit_estimate_inr_ha": 45000,
      "market_demand": "High",
      "msp_inr_quintal": 2183,
      "risk_level": "Low",
      "key_advantages": ["Suits your soil pH", "Good rainfall match"],
      "cultivation_tips": ["Plant after first rain", "Use certified seeds"],
      "government_support": ["PM-Kisan", "Crop Insurance available"]
    }}
  ],
  "best_crop": "Rice",
  "season_calendar": "Sow in June-July, harvest in November",
  "overall_recommendation": "Based on your conditions...",
  "market_outlook": "Rice prices expected to remain strong",
  "intercropping_suggestion": "Consider maize-soybean intercropping"
}}"""

        try:
            response_text = await watsonx_service.generate(
                prompt=prompt,
                system_prompt=self.system_prompt,
                temperature=0.3,
                max_tokens=2000,
            )

            # Parse JSON
            cleaned = response_text.strip()
            if "```json" in cleaned:
                cleaned = cleaned.split("```json")[1].split("```")[0]
            elif "```" in cleaned:
                cleaned = cleaned.split("```")[1].split("```")[0]

            data = json.loads(cleaned.strip())

        except Exception as e:
            logger.error(f"Crop recommendation parse error: {e}")
            # Fallback response
            data = self._get_fallback_recommendations(season, soil_type, rainfall)
            response_text = self._format_text_response(data, language)

        # Format human-readable response
        readable_response = self._format_response_text(data, language)

        elapsed = int((time.time() - start) * 1000)
        return self._build_response(
            response_text=readable_response,
            intent="crop_recommendation",
            data=data,
            sources=["ICAR Crop Guidelines", "KVK Recommendations", "State Agriculture Dept"],
            confidence=0.90,
            follow_up_questions=[
                "Would you like detailed cultivation guide for the top crop?",
                "Shall I check current market prices for these crops?",
                "Do you want to know about government schemes for these crops?",
            ],
            processing_time_ms=elapsed,
        )

    def _format_response_text(self, data: Dict, language: str) -> str:
        """Format recommendations as readable text."""
        top_crops = data.get("top_crops", [])
        best = data.get("best_crop", "")
        recommendation = data.get("overall_recommendation", "")

        if language == "hi":
            text = f"🌾 फसल सिफारिश:\n\nसबसे अच्छी फसल: {best}\n\n"
        elif language == "od":
            text = f"🌾 ଫସଲ ସୁପାରିଶ:\n\nସର୍ବୋତ୍ତମ ଫସଲ: {best}\n\n"
        else:
            text = f"🌾 Crop Recommendations:\n\nBest Crop: **{best}**\n\n"

        for crop in top_crops[:3]:
            text += f"**{crop['rank']}. {crop['crop_name']}** (Score: {crop['suitability_score']}/100)\n"
            text += f"   • Expected Yield: {crop['expected_yield_quintals_ha']} q/ha\n"
            text += f"   • Profit Estimate: ₹{crop.get('profit_estimate_inr_ha', 'N/A')}/ha\n"
            text += f"   • Duration: {crop['duration_days']} days\n\n"

        text += f"\n📊 {recommendation}"
        return text

    def _get_fallback_recommendations(self, season: str, soil_type: str, rainfall: float) -> Dict:
        """Fallback recommendations based on season."""
        kharif_crops = [
            {"rank": 1, "crop_name": "Rice", "hindi_name": "धान", "suitability_score": 88,
             "expected_yield_quintals_ha": 40, "duration_days": 120, "water_requirement": "High",
             "profit_estimate_inr_ha": 42000, "msp_inr_quintal": 2183, "risk_level": "Low",
             "key_advantages": ["Good market demand"], "cultivation_tips": ["Use hybrid seeds"],
             "government_support": ["PM-Kisan"]},
            {"rank": 2, "crop_name": "Maize", "hindi_name": "मक्का", "suitability_score": 82,
             "expected_yield_quintals_ha": 35, "duration_days": 90, "water_requirement": "Medium",
             "profit_estimate_inr_ha": 38000, "msp_inr_quintal": 2090, "risk_level": "Low",
             "key_advantages": ["Drought tolerant"], "cultivation_tips": ["Good for dryland"],
             "government_support": ["PM-Kisan"]},
        ]
        rabi_crops = [
            {"rank": 1, "crop_name": "Wheat", "hindi_name": "गेहूं", "suitability_score": 90,
             "expected_yield_quintals_ha": 45, "duration_days": 110, "water_requirement": "Medium",
             "profit_estimate_inr_ha": 50000, "msp_inr_quintal": 2275, "risk_level": "Low",
             "key_advantages": ["High MSP"], "cultivation_tips": ["Sow in October-November"],
             "government_support": ["PM-Kisan", "PM Fasal Bima"]},
        ]
        crops = kharif_crops if season.lower() == "kharif" else rabi_crops
        return {
            "top_crops": crops,
            "best_crop": crops[0]["crop_name"],
            "overall_recommendation": f"Based on {season} season conditions, these crops are recommended.",
            "season_calendar": "Follow regional agricultural calendar",
            "market_outlook": "Prices expected to be stable"
        }

    def _format_text_response(self, data: Dict, language: str) -> str:
        return self._format_response_text(data, language)
