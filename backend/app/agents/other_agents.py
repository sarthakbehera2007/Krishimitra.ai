"""
KrishiMitra AI - Remaining Agents (7-13)
Fertilizer, Pest Control, Irrigation, Soil, Farmer Profile,
Sustainability, and Decision Fusion Agents
"""
import json
import time
from typing import Any, Dict, List, Optional
from app.agents.base_agent import BaseAgent
from app.services.watsonx_service import watsonx_service
from app.services.chroma_service import chroma_service
from app.core.config import settings
from loguru import logger


# ═══════════════════════════════════════════════════════════════
# AGENT 2: Farmer Profile Agent
# ═══════════════════════════════════════════════════════════════
class FarmerProfileAgent(BaseAgent):
    """Manages and enriches farmer profile context for personalization."""

    def __init__(self):
        super().__init__("farmer_profile", "Manages farmer profile and personalization context")

    async def process(self, query: str, farmer_profile: Optional[Dict] = None,
                      context: Optional[Dict] = None, language: str = "en") -> Dict[str, Any]:
        start = time.time()
        if not farmer_profile:
            return self._build_response(
                "Please complete your farmer profile to get personalized recommendations.",
                "profile_incomplete", processing_time_ms=0)

        name = farmer_profile.get("name", "Farmer")
        state = farmer_profile.get("location", {}).get("state", "India")
        land = farmer_profile.get("total_land_hectares", 1)
        practice = farmer_profile.get("farming_practice", "conventional")

        prompt = f"""Farmer Profile Summary for {name}:
- Location: {state}
- Land: {land} hectares
- Practice: {practice}
- Query: {query}

Provide a personalized profile analysis and suggest profile improvements."""

        response = await self._llm_call(prompt)
        elapsed = int((time.time() - start) * 1000)
        return self._build_response(
            response, "profile_analysis",
            data={"profile": farmer_profile, "completeness_score": self._calc_completeness(farmer_profile)},
            processing_time_ms=elapsed)

    def _calc_completeness(self, profile: Dict) -> int:
        fields = ["name", "email", "phone", "location", "total_land_hectares", "plots", "farming_practice"]
        filled = sum(1 for f in fields if profile.get(f))
        return int((filled / len(fields)) * 100)


# ═══════════════════════════════════════════════════════════════
# AGENT 4: Soil Analysis Agent
# ═══════════════════════════════════════════════════════════════
class SoilAnalysisAgent(BaseAgent):
    """Analyzes soil health card data and recommends soil amendments."""

    def __init__(self):
        super().__init__("soil_analysis", "Analyzes soil parameters and recommends amendments")

    async def process(self, query: str, farmer_profile: Optional[Dict] = None,
                      context: Optional[Dict] = None, language: str = "en") -> Dict[str, Any]:
        start = time.time()
        ctx = context or {}
        ph = ctx.get("ph", 7.0)
        nitrogen = ctx.get("nitrogen_kg_ha", 240)
        phosphorus = ctx.get("phosphorus_kg_ha", 25)
        potassium = ctx.get("potassium_kg_ha", 205)
        organic_carbon = ctx.get("organic_carbon_percent", 0.8)
        soil_type = ctx.get("soil_type", "alluvial")

        rag_context = await chroma_service.get_farming_context(
            f"soil analysis {soil_type} pH {ph} nitrogen deficiency recommendations")

        prompt = f"""Analyze this soil health data for an Indian farmer:

SOIL TEST RESULTS:
- Soil Type: {soil_type}
- pH: {ph} ({'Acidic' if ph < 6.5 else 'Alkaline' if ph > 7.5 else 'Neutral'})
- Nitrogen: {nitrogen} kg/ha ({'Deficient' if nitrogen < 280 else 'Adequate' if nitrogen < 560 else 'Excess'})
- Phosphorus: {phosphorus} kg/ha ({'Deficient' if phosphorus < 25 else 'Adequate' if phosphorus < 55 else 'Excess'})
- Potassium: {potassium} kg/ha ({'Deficient' if potassium < 110 else 'Adequate' if potassium < 280 else 'Excess'})
- Organic Carbon: {organic_carbon}% ({'Very Low' if organic_carbon < 0.5 else 'Low' if organic_carbon < 0.75 else 'Medium' if organic_carbon < 1.25 else 'High'})

Knowledge Base: {rag_context}

Query: {query}

Provide:
1. Overall soil health score (0-100)
2. Status of each parameter (deficient/adequate/excess)
3. Specific amendments needed (lime/gypsum/green manure)
4. Fertilizer corrections with exact doses
5. Best crops for this soil condition
6. Organic improvement plan for next 2 seasons"""

        response = await watsonx_service.generate(
            prompt=prompt, system_prompt="You are an expert Indian soil scientist.",
            temperature=0.3, max_tokens=1000)

        health_score = self._calc_health_score(ph, nitrogen, phosphorus, potassium, organic_carbon)
        elapsed = int((time.time() - start) * 1000)
        return self._build_response(
            response, "soil_analysis",
            data={"health_score": health_score, "ph": ph, "nitrogen": nitrogen,
                  "phosphorus": phosphorus, "potassium": potassium, "organic_carbon": organic_carbon},
            sources=["ICAR Soil Guidelines", "Soil Health Card Manual", "FAO Soil Standards"],
            confidence=0.88, processing_time_ms=elapsed)

    def _calc_health_score(self, ph, n, p, k, oc) -> int:
        score = 100
        if ph < 5.5 or ph > 8.5: score -= 20
        elif ph < 6.0 or ph > 8.0: score -= 10
        if n < 280: score -= 15
        if p < 25: score -= 10
        if k < 110: score -= 10
        if oc < 0.5: score -= 20
        elif oc < 0.75: score -= 10
        return max(0, score)


# ═══════════════════════════════════════════════════════════════
# AGENT 7: Fertilizer Advisor Agent
# ═══════════════════════════════════════════════════════════════
class FertilizerAdvisorAgent(BaseAgent):
    """NPK calculations and fertilizer recommendations for Indian crops."""

    # NPK requirements (kg/ha) for major Indian crops
    NPK_REQUIREMENTS = {
        "rice": {"N": 120, "P": 60, "K": 60, "spacing_cm": "20x15"},
        "wheat": {"N": 120, "P": 60, "K": 40, "spacing_cm": "22.5cm rows"},
        "maize": {"N": 150, "P": 75, "K": 75, "spacing_cm": "60x25"},
        "cotton": {"N": 120, "P": 60, "K": 60, "spacing_cm": "90x60"},
        "sugarcane": {"N": 250, "P": 115, "K": 120, "spacing_cm": "90cm rows"},
        "tomato": {"N": 120, "P": 90, "K": 120, "spacing_cm": "60x45"},
        "onion": {"N": 100, "P": 50, "K": 100, "spacing_cm": "15x10"},
        "soybean": {"N": 30, "P": 80, "K": 40, "spacing_cm": "45x5"},
        "groundnut": {"N": 25, "P": 50, "K": 75, "spacing_cm": "30x10"},
    }

    def __init__(self):
        super().__init__("fertilizer_agent", "NPK fertilizer recommendations and schedules")

    async def process(self, query: str, farmer_profile: Optional[Dict] = None,
                      context: Optional[Dict] = None, language: str = "en") -> Dict[str, Any]:
        start = time.time()
        ctx = context or {}
        crop = ctx.get("crop", "wheat")
        area = ctx.get("area_hectares", 1.0)
        soil_n = ctx.get("soil_nitrogen_kg_ha", 240)
        soil_p = ctx.get("soil_phosphorus_kg_ha", 25)
        soil_k = ctx.get("soil_potassium_kg_ha", 205)
        farming_practice = ctx.get("farming_practice", "conventional")

        npk = self.NPK_REQUIREMENTS.get(crop.lower(), {"N": 120, "P": 60, "K": 60})
        needed_n = max(0, npk["N"] - soil_n * 0.3)
        needed_p = max(0, npk["P"] - soil_p * 0.5)
        needed_k = max(0, npk["K"] - soil_k * 0.2)

        prompt = f"""Fertilizer Recommendation for Indian Farmer:

CROP: {crop.upper()} | AREA: {area} hectares | PRACTICE: {farming_practice}

NPK REQUIREMENTS (kg/ha):
- Required N: {npk['N']} | Current soil: {soil_n} | Deficit: {needed_n:.0f} kg/ha
- Required P: {npk['P']} | Current soil: {soil_p} | Deficit: {needed_p:.0f} kg/ha
- Required K: {npk['K']} | Current soil: {soil_k} | Deficit: {needed_k:.0f} kg/ha

Farmer's Query: {query}

Provide COMPLETE fertilizer schedule:
1. Basal dose (at planting): exact quantities of Urea/DAP/MOP per hectare
2. Top dress 1 (20-25 DAS): doses and timing
3. Top dress 2 (40-45 DAS): doses and timing
4. Micronutrient application (Zinc/Boron if needed)
5. {'Organic alternatives: FYM/Compost/Vermicompost amounts' if farming_practice == 'organic' else 'Cost estimate in INR for total fertilizer'}
6. Total cost for {area} hectares
7. Key application tips (time of day, soil moisture needed)

Use Indian fertilizer brand names. Provide actual kg amounts."""

        response = await watsonx_service.generate(
            prompt=prompt, system_prompt=self.system_prompt,
            temperature=0.3, max_tokens=1200)

        schedule = self._build_schedule(crop, needed_n, needed_p, needed_k, area)
        elapsed = int((time.time() - start) * 1000)
        return self._build_response(
            response, "fertilizer_advice",
            data={"schedule": schedule, "crop": crop, "area_ha": area,
                  "total_n_kg": needed_n * area, "total_p_kg": needed_p * area,
                  "total_k_kg": needed_k * area},
            sources=["ICAR Fertilizer Guidelines", "NABARD Nutrient Management"],
            confidence=0.87, processing_time_ms=elapsed)

    def _build_schedule(self, crop: str, n: float, p: float, k: float, area: float) -> List[Dict]:
        urea_qty = round(n * 2.17 * area, 1)  # N to Urea conversion (46% N)
        dap_qty = round(p * 2.17 * area, 1)   # P to DAP (23% N, 46% P2O5)
        mop_qty = round(k * 1.67 * area, 1)   # K to MOP (60% K2O)
        return [
            {"stage": "Basal (Before sowing)", "urea_kg": round(urea_qty * 0.5),
             "dap_kg": dap_qty, "mop_kg": mop_qty, "timing": "2-3 days before sowing"},
            {"stage": "Top Dress 1 (20-25 DAS)", "urea_kg": round(urea_qty * 0.3),
             "dap_kg": 0, "mop_kg": 0, "timing": "After first irrigation"},
            {"stage": "Top Dress 2 (40-45 DAS)", "urea_kg": round(urea_qty * 0.2),
             "dap_kg": 0, "mop_kg": 0, "timing": "Before tasseling/flowering"},
        ]


# ═══════════════════════════════════════════════════════════════
# AGENT 8: Pest Control Agent
# ═══════════════════════════════════════════════════════════════
class PestControlAgent(BaseAgent):
    """IPM (Integrated Pest Management) recommendations for Indian crops."""

    def __init__(self):
        super().__init__("pest_control", "Integrated pest management and control strategies")

    async def process(self, query: str, farmer_profile: Optional[Dict] = None,
                      context: Optional[Dict] = None, language: str = "en") -> Dict[str, Any]:
        start = time.time()
        ctx = context or {}
        crop = ctx.get("crop", "rice")
        pest = ctx.get("pest", "")

        rag_context = await chroma_service.get_farming_context(
            f"{crop} pest control {pest} IPM spray schedule India")

        prompt = f"""IPM Pest Control Advisory for Indian Farmer:

CROP: {crop} | PEST/PROBLEM: {pest or 'general pests'}
QUERY: {query}

Knowledge Base: {rag_context}

Provide Integrated Pest Management plan:
1. Pest identification (name in English and Hindi)
2. Severity assessment and economic threshold
3. CULTURAL control: crop rotation, resistant varieties
4. BIOLOGICAL control: natural enemies, biopesticides
5. CHEMICAL control: pesticide name, dose, timing, safety interval
6. Organic options: neem oil, pheromone traps, yellow sticky traps
7. Spray schedule (which days, morning/evening, pressure)
8. Safety precautions for farmer and environment
9. Estimated cost of management per hectare"""

        response = await watsonx_service.generate(
            prompt=prompt, system_prompt=self.system_prompt,
            temperature=0.4, max_tokens=1000)

        elapsed = int((time.time() - start) * 1000)
        return self._build_response(
            response, "pest_control",
            sources=["ICAR IPM Guidelines", "WHO Pesticide Safety", "CIBRC Approved List"],
            confidence=0.85, processing_time_ms=elapsed)


# ═══════════════════════════════════════════════════════════════
# AGENT 9: Irrigation Agent
# ═══════════════════════════════════════════════════════════════
class IrrigationAgent(BaseAgent):
    """Water management and irrigation scheduling for Indian crops."""

    # Water requirements (mm) by crop stage
    WATER_REQUIREMENTS = {
        "rice": {"germination": 50, "vegetative": 150, "flowering": 100, "maturity": 50},
        "wheat": {"germination": 40, "vegetative": 120, "flowering": 80, "maturity": 40},
        "maize": {"germination": 40, "vegetative": 130, "flowering": 90, "maturity": 40},
        "sugarcane": {"germination": 80, "vegetative": 300, "flowering": 200, "maturity": 80},
        "tomato": {"germination": 30, "vegetative": 100, "flowering": 120, "maturity": 60},
    }

    def __init__(self):
        super().__init__("irrigation_agent", "Water management and irrigation planning")

    async def process(self, query: str, farmer_profile: Optional[Dict] = None,
                      context: Optional[Dict] = None, language: str = "en") -> Dict[str, Any]:
        start = time.time()
        ctx = context or {}
        crop = ctx.get("crop", "wheat")
        area = ctx.get("area_hectares", 1.0)
        irrigation_type = ctx.get("irrigation_type", "flood")
        growth_stage = ctx.get("growth_stage", "vegetative")
        rainfall_last_week = ctx.get("rainfall_mm_last_week", 5.0)
        temp = ctx.get("temperature_c", 28)

        water_req = self.WATER_REQUIREMENTS.get(crop.lower(), {}).get(growth_stage, 100)
        water_deficit = max(0, water_req - rainfall_last_week)

        prompt = f"""Irrigation Advisory for Indian Farmer:

CROP: {crop} | AREA: {area}ha | STAGE: {growth_stage}
IRRIGATION TYPE: {irrigation_type}
LAST WEEK RAINFALL: {rainfall_last_week}mm
TEMPERATURE: {temp}°C
WATER DEFICIT: {water_deficit:.0f}mm

QUERY: {query}

Provide irrigation schedule:
1. Should farmer irrigate TODAY? (yes/no with reason)
2. How much water to apply (liters per hectare)
3. Best time of day for irrigation
4. Irrigation interval (every X days)
5. Water saving tips for {irrigation_type} system
6. Efficiency improvement suggestions
7. Signs of over/under irrigation to watch
8. Expected water cost (₹/hectare)"""

        response = await watsonx_service.generate(
            prompt=prompt, system_prompt=self.system_prompt,
            temperature=0.3, max_tokens=900)

        schedule = self._build_irrigation_schedule(crop, growth_stage, water_deficit, irrigation_type, area)
        elapsed = int((time.time() - start) * 1000)
        return self._build_response(
            response, "irrigation_plan",
            data={"schedule": schedule, "water_deficit_mm": water_deficit,
                  "irrigate_today": water_deficit > 20},
            sources=["ICAR Water Management", "PMKSY Guidelines", "ICRISAT Irrigation Data"],
            confidence=0.86, processing_time_ms=elapsed)

    def _build_irrigation_schedule(self, crop, stage, deficit, irr_type, area) -> List[Dict]:
        freq = {"flood": 7, "drip": 2, "sprinkler": 4, "furrow": 5}.get(irr_type, 7)
        water_per_ha = deficit * 10000 / 1000  # mm to liters/ha (1mm = 10,000L/ha)
        return [
            {"day": "Today", "water_liters_ha": round(water_per_ha),
             "duration_hours": round(water_per_ha / 50000, 1), "method": irr_type},
            {"day": f"Day {freq}", "water_liters_ha": round(water_per_ha * 0.8),
             "duration_hours": round(water_per_ha * 0.8 / 50000, 1), "method": irr_type},
        ]


# ═══════════════════════════════════════════════════════════════
# AGENT 12: Sustainability Agent
# ═══════════════════════════════════════════════════════════════
class SustainabilityAgent(BaseAgent):
    """Eco-friendly farming, organic practices, and climate-smart agriculture."""

    def __init__(self):
        super().__init__("sustainability_agent", "Sustainable and organic farming guidance")

    async def process(self, query: str, farmer_profile: Optional[Dict] = None,
                      context: Optional[Dict] = None, language: str = "en") -> Dict[str, Any]:
        start = time.time()

        rag_context = await chroma_service.get_farming_context(
            f"sustainable organic farming India ZBNF natural {query}")

        prompt = f"""Sustainable Farming Advisory for Indian Farmer:

QUERY: {query}
Knowledge Base: {rag_context}

Provide eco-friendly farming guidance:
1. Organic alternatives to chemical inputs
2. Zero Budget Natural Farming (ZBNF) practices applicable
3. Soil health improvement through natural methods
4. Water conservation techniques
5. Biodiversity promotion (beneficial insects, birds)
6. Carbon sequestration benefits
7. Organic certification pathway (India Organic/NPOP)
8. Economic benefits of transitioning to organic
9. Government support for organic farming
10. Success stories from similar farmers"""

        response = await watsonx_service.generate(
            prompt=prompt, system_prompt=self.system_prompt,
            temperature=0.5, max_tokens=1000)

        elapsed = int((time.time() - start) * 1000)
        return self._build_response(
            response, "sustainability",
            sources=["ICAR Organic Farming", "ZBNF Manual", "FAO Sustainability Guidelines"],
            confidence=0.82, processing_time_ms=elapsed)


# ═══════════════════════════════════════════════════════════════
# AGENT 13: Decision Fusion Agent
# ═══════════════════════════════════════════════════════════════
class DecisionFusionAgent(BaseAgent):
    """
    Synthesizes outputs from multiple agents into a coherent,
    actionable final recommendation for the farmer.
    """

    def __init__(self):
        super().__init__("decision_fusion", "Synthesizes all agent outputs into final recommendations")

    async def process(self, query: str, farmer_profile: Optional[Dict] = None,
                      context: Optional[Dict] = None, language: str = "en") -> Dict[str, Any]:
        start = time.time()
        ctx = context or {}
        agent_outputs = ctx.get("agent_outputs", {})

        # Combine all agent insights
        synthesis_text = ""
        for agent_name, output in agent_outputs.items():
            if isinstance(output, dict) and output.get("response"):
                synthesis_text += f"\n[{agent_name.upper()}]:\n{output['response'][:500]}\n"

        prompt = f"""Synthesize these farming agent outputs into ONE comprehensive recommendation:

FARMER QUERY: {query}

AGENT OUTPUTS:
{synthesis_text}

Create a SINGLE, coherent, prioritized action plan for the farmer:
1. IMMEDIATE ACTIONS (do today)
2. THIS WEEK actions
3. THIS SEASON planning
4. LONG TERM strategy

Be concise, specific, and actionable. No repetition. Rank by importance."""

        response = await watsonx_service.generate(
            prompt=prompt,
            system_prompt="You are a master agricultural advisor synthesizing expert opinions.",
            temperature=0.4, max_tokens=1200)

        elapsed = int((time.time() - start) * 1000)
        return self._build_response(
            response, "decision_fusion",
            data={"synthesized_from": list(agent_outputs.keys())},
            confidence=0.92, processing_time_ms=elapsed)
