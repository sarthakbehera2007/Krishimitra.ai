"""
KrishiMitra AI - Agent Orchestrator
Routes queries to the appropriate agent and manages multi-agent coordination
"""
import time
from typing import Any, Dict, List, Optional
from loguru import logger

from app.agents.intent_routing_agent import IntentRoutingAgent
from app.agents.other_agents import (
    FarmerProfileAgent, SoilAnalysisAgent, FertilizerAdvisorAgent,
    PestControlAgent, IrrigationAgent, SustainabilityAgent, DecisionFusionAgent
)
from app.agents.crop_recommendation_agent import CropRecommendationAgent
from app.agents.plant_disease_agent import PlantDiseaseAgent
from app.agents.weather_intelligence_agent import WeatherIntelligenceAgent
from app.agents.market_price_agent import MarketPriceAgent
from app.agents.government_scheme_agent import GovernmentSchemeAgent


class AgentOrchestrator:
    """
    Central orchestrator for the KrishiMitra multi-agent system.
    Routes queries, coordinates agents, and returns unified responses.
    """

    def __init__(self):
        # Initialize all 13 agents
        self.intent_agent = IntentRoutingAgent()
        self.farmer_profile_agent = FarmerProfileAgent()
        self.weather_agent = WeatherIntelligenceAgent()
        self.soil_agent = SoilAnalysisAgent()
        self.crop_agent = CropRecommendationAgent()
        self.disease_agent = PlantDiseaseAgent()
        self.fertilizer_agent = FertilizerAdvisorAgent()
        self.pest_agent = PestControlAgent()
        self.irrigation_agent = IrrigationAgent()
        self.scheme_agent = GovernmentSchemeAgent()
        self.market_agent = MarketPriceAgent()
        self.sustainability_agent = SustainabilityAgent()
        self.fusion_agent = DecisionFusionAgent()

        # Intent → Agent mapping
        self._agent_map = {
            "crop_recommendation": self.crop_agent,
            "disease_diagnosis": self.disease_agent,
            "weather_query": self.weather_agent,
            "soil_analysis": self.soil_agent,
            "fertilizer_advice": self.fertilizer_agent,
            "pest_control": self.pest_agent,
            "irrigation_plan": self.irrigation_agent,
            "government_schemes": self.scheme_agent,
            "market_prices": self.market_agent,
            "sustainability": self.sustainability_agent,
            "profile_management": self.farmer_profile_agent,
            "general_farming": self.crop_agent,  # Default to crop agent
        }

        logger.info("AgentOrchestrator initialized with 13 agents")

    async def process_query(
        self,
        query: str,
        farmer_profile: Optional[Dict] = None,
        context: Optional[Dict] = None,
        language: str = "en",
        multi_agent: bool = False,
    ) -> Dict[str, Any]:
        """
        Main entry point for processing farmer queries.
        1. Classify intent using Intent Routing Agent
        2. Route to specialist agent
        3. Optionally fuse multiple agent responses
        """
        overall_start = time.time()

        # Step 1: Classify intent
        intent_result = await self.intent_agent.process(
            query=query,
            farmer_profile=farmer_profile,
            context=context,
            language=language,
        )

        intent = intent_result.get("data", {}).get("classified_intent", "general_farming")
        confidence = intent_result.get("data", {}).get("confidence", 0.5)
        logger.info(f"Intent classified: {intent} (confidence: {confidence:.2f})")

        # Step 2: Route to specialist agent
        specialist_agent = self._agent_map.get(intent, self.crop_agent)

        primary_response = await specialist_agent.process(
            query=query,
            farmer_profile=farmer_profile,
            context=context,
            language=language,
        )

        # Step 3: Multi-agent mode for complex queries
        if multi_agent or confidence < 0.7:
            # Gather insights from complementary agents
            complementary = self._get_complementary_agents(intent)
            agent_outputs = {specialist_agent.agent_name: primary_response}

            for agent in complementary[:2]:  # Max 2 complementary agents
                try:
                    result = await agent.process(
                        query=query,
                        farmer_profile=farmer_profile,
                        context=context,
                        language=language,
                    )
                    agent_outputs[agent.agent_name] = result
                except Exception as e:
                    logger.warning(f"Complementary agent {agent.agent_name} failed: {e}")

            # Fuse all outputs
            fusion_context = {"agent_outputs": agent_outputs}
            fused_response = await self.fusion_agent.process(
                query=query,
                farmer_profile=farmer_profile,
                context=fusion_context,
                language=language,
            )
            primary_response["fused_response"] = fused_response.get("response")
            primary_response["multi_agent"] = True

        total_time = int((time.time() - overall_start) * 1000)
        primary_response["total_processing_ms"] = total_time
        primary_response["intent"] = intent
        primary_response["intent_confidence"] = confidence

        return primary_response

    def _get_complementary_agents(self, intent: str) -> list:
        """Return complementary agents to enrich responses for given intent."""
        complementary_map = {
            "crop_recommendation": [self.weather_agent, self.market_agent],
            "disease_diagnosis": [self.fertilizer_agent, self.pest_agent],
            "weather_query": [self.irrigation_agent, self.crop_agent],
            "soil_analysis": [self.fertilizer_agent, self.crop_agent],
            "fertilizer_advice": [self.soil_agent, self.sustainability_agent],
            "pest_control": [self.disease_agent, self.sustainability_agent],
            "irrigation_plan": [self.weather_agent, self.soil_agent],
            "government_schemes": [self.market_agent, self.crop_agent],
            "market_prices": [self.crop_agent, self.scheme_agent],
            "sustainability": [self.fertilizer_agent, self.soil_agent],
        }
        return complementary_map.get(intent, [])

    async def get_dashboard_insights(
        self,
        farmer_profile: Dict,
        language: str = "en",
    ) -> Dict[str, Any]:
        """
        Generate comprehensive dashboard insights by running
        weather, market, and scheme agents in parallel.
        """
        import asyncio

        location = farmer_profile.get("location", {})
        ctx = {
            "latitude": location.get("latitude"),
            "longitude": location.get("longitude"),
            "location": location.get("district", "Delhi"),
            "state": location.get("state", "Delhi"),
        }

        # Run agents concurrently for dashboard
        weather_task = self.weather_agent.process(
            "Current weather conditions", farmer_profile, ctx, language)
        scheme_task = self.scheme_agent.process(
            "Which schemes am I eligible for", farmer_profile, ctx, language)

        # Get current crop for market prices
        current_crop = "Wheat"
        plots = farmer_profile.get("plots", [])
        if plots:
            current_crop = plots[0].get("current_crop", "Wheat") or "Wheat"

        market_task = self.market_agent.process(
            f"Current price for {current_crop}", farmer_profile,
            {"crop": current_crop, "state": location.get("state")}, language)

        results = await asyncio.gather(
            weather_task, scheme_task, market_task,
            return_exceptions=True
        )

        weather, schemes, market = results
        return {
            "weather": weather if not isinstance(weather, Exception) else {},
            "schemes": schemes if not isinstance(schemes, Exception) else {},
            "market": market if not isinstance(market, Exception) else {},
        }


# Singleton orchestrator instance
orchestrator = AgentOrchestrator()
