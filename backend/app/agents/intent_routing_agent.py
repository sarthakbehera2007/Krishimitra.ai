"""
KrishiMitra AI - Agent 1: Intent Routing Agent
Classifies farmer queries and routes to specialist agents
"""
import json
import time
from typing import Any, Dict, Optional
from loguru import logger
from app.agents.base_agent import BaseAgent
from app.services.watsonx_service import watsonx_service


class IntentRoutingAgent(BaseAgent):
    """
    The gateway agent that classifies every incoming query.
    Routes to the most appropriate specialist agent.
    """

    INTENTS = {
        "crop_recommendation": ["crop", "plant", "grow", "sow", "kharif", "rabi", "seed", "cultivation"],
        "disease_diagnosis": ["disease", "pest", "infection", "leaves", "yellow", "wilt", "rot", "blight", "sick", "fungus"],
        "weather_query": ["weather", "rain", "temperature", "forecast", "monsoon", "drought", "flood", "wind"],
        "soil_analysis": ["soil", "pH", "nitrogen", "phosphorus", "potassium", "organic", "NPK", "fertility"],
        "fertilizer_advice": ["fertilizer", "manure", "urea", "DAP", "compost", "nutrient", "feed"],
        "pest_control": ["insect", "pest", "weed", "locust", "spray", "pesticide", "fumigation"],
        "irrigation_plan": ["water", "irrigation", "drip", "sprinkler", "bore well", "canal", "moisture"],
        "government_schemes": ["scheme", "subsidy", "PM-Kisan", "insurance", "loan", "yojana", "KCC"],
        "market_prices": ["price", "mandi", "sell", "market", "rate", "MSP", "NAM"],
        "sustainability": ["organic", "natural", "eco", "sustainable", "ZBNF", "biofertilizer"],
        "general_farming": [],
    }

    def __init__(self):
        super().__init__(
            agent_name="intent_router",
            agent_description="Classifies farmer queries and routes to specialist agents",
        )

    async def process(
        self,
        query: str,
        farmer_profile: Optional[Dict] = None,
        context: Optional[Dict] = None,
        language: str = "en",
    ) -> Dict[str, Any]:
        start = time.time()

        # Fast keyword-based pre-classification
        keyword_intent = self._keyword_classify(query.lower())

        # Use Granite for confident classification
        classification_prompt = f"""Classify this Indian farmer's query into exactly ONE intent category.

Query: "{query}"

Categories:
- crop_recommendation: which crops to grow, crop selection, farming calendar
- disease_diagnosis: plant disease, crop infection, yellowing leaves, wilting
- weather_query: weather conditions, rainfall, temperature, drought, flood
- soil_analysis: soil testing, soil health, soil pH, soil fertility
- fertilizer_advice: fertilizer recommendation, NPK, manure, compost
- pest_control: pest management, insects, weeds, spray schedule
- irrigation_plan: water management, irrigation, scheduling
- government_schemes: subsidies, PM-Kisan, crop insurance, government loans
- market_prices: mandi prices, crop selling, market rates, MSP
- sustainability: organic farming, eco-friendly, natural farming
- general_farming: general agricultural questions

Keyword hint: {keyword_intent}

Respond with ONLY valid JSON:
{{"intent": "category_name", "confidence": 0.95, "sub_topic": "brief topic description"}}"""

        try:
            response_text = await watsonx_service.generate(
                prompt=classification_prompt,
                temperature=0.1,  # Low temperature for deterministic classification
                max_tokens=100,
            )

            # Parse JSON response
            # Strip markdown code blocks if present
            cleaned = response_text.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.split("```")[1]
                if cleaned.startswith("json"):
                    cleaned = cleaned[4:]
            classification = json.loads(cleaned.strip())

        except (json.JSONDecodeError, Exception) as e:
            logger.warning(f"Intent classification fallback: {e}")
            classification = {
                "intent": keyword_intent,
                "confidence": 0.6,
                "sub_topic": query[:50]
            }

        elapsed = int((time.time() - start) * 1000)
        return self._build_response(
            response_text=classification.get("intent", "general_farming"),
            intent=classification.get("intent", "general_farming"),
            data={
                "classified_intent": classification.get("intent"),
                "confidence": classification.get("confidence", 0.6),
                "sub_topic": classification.get("sub_topic", ""),
                "keyword_hint": keyword_intent,
            },
            confidence=classification.get("confidence", 0.6),
            processing_time_ms=elapsed,
        )

    def _keyword_classify(self, query: str) -> str:
        """Fast keyword-based classification as fallback."""
        scores = {}
        for intent, keywords in self.INTENTS.items():
            score = sum(1 for kw in keywords if kw in query)
            if score > 0:
                scores[intent] = score

        if scores:
            return max(scores, key=scores.get)
        return "general_farming"
