"""
KrishiMitra AI - IBM watsonx.ai Service
Direct integration with IBM Granite 4.0 8B Instruct
"""
import time
from typing import Optional, List, Dict, Any, AsyncGenerator
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential
from app.core.config import settings


class WatsonxService:
    """
    IBM watsonx.ai service wrapper for Granite 4.0 inference.
    Handles model calls, embeddings, and prompt templating.
    """

    def __init__(self):
        self._client = None
        self._model = None
        self._embedding_model = None

    def _is_configured(self) -> bool:
        return bool(settings.WATSONX_API_KEY and settings.WATSONX_PROJECT_ID)

    def _fallback_response(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        prompt_lower = prompt.lower()
        if "disease" in prompt_lower or "yellow" in prompt_lower or "spots" in prompt_lower or "leaf" in prompt_lower:
            return (
                "Based on your symptoms, this looks like a possible crop health issue. "
                "Inspect the affected leaves closely, remove damaged parts, avoid overwatering, and check for fungal or pest pressure. "
                "If the problem spreads quickly, contact a local agricultural officer or extension center for confirmation."
            )
        if "crop" in prompt_lower or "plant" in prompt_lower or "grow" in prompt_lower:
            return (
                "For a practical farmer-friendly response, start with a seasonal crop plan based on soil, rainfall, and market demand. "
                "Choose short-duration, resilient varieties, use soil testing, and keep irrigation and pest monitoring consistent."
            )
        return (
            "I’m running in local advisory mode because the IBM watsonx.ai credentials are not configured yet. "
            "I can still help with general farming guidance, crop planning, disease checks, and practical next steps for your farm."
        )

    def _get_client(self):
        if self._client is None:
            try:
                from ibm_watsonx_ai import APIClient, Credentials
            except Exception as exc:
                raise RuntimeError("ibm_watsonx_ai is not installed") from exc

            credentials = Credentials(
                url=settings.WATSONX_URL,
                api_key=settings.WATSONX_API_KEY,
            )
            self._client = APIClient(credentials=credentials, project_id=settings.WATSONX_PROJECT_ID)
        return self._client

    def _get_model(self):
        if self._model is None:
            try:
                from ibm_watsonx_ai import Credentials
                from ibm_watsonx_ai.foundation_models import ModelInference
                from ibm_watsonx_ai.foundation_models.schema import TextGenParameters
            except Exception as exc:
                raise RuntimeError("ibm_watsonx_ai is not installed") from exc

            self._model = ModelInference(
                model_id=settings.WATSONX_MODEL_ID,
                credentials=Credentials(
                    url=settings.WATSONX_URL,
                    api_key=settings.WATSONX_API_KEY,
                ),
                project_id=settings.WATSONX_PROJECT_ID,
                params=TextGenParameters(
                    max_new_tokens=settings.WATSONX_MAX_TOKENS,
                    temperature=settings.WATSONX_TEMPERATURE,
                    top_p=settings.WATSONX_TOP_P,
                    top_k=settings.WATSONX_TOP_K,
                    min_new_tokens=settings.WATSONX_MIN_NEW_TOKENS,
                    repetition_penalty=settings.WATSONX_REPETITION_PENALTY,
                )
            )
        return self._model

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """Generate text using IBM Granite 4.0."""
        if not self._is_configured():
            logger.warning("watsonx.ai credentials are missing; returning fallback response")
            return self._fallback_response(prompt, system_prompt)

        start = time.time()

        # Build the full prompt with system context
        if system_prompt:
            full_prompt = f"<|system|>\n{system_prompt}\n<|user|>\n{prompt}\n<|assistant|>\n"
        else:
            full_prompt = prompt

        try:
            from ibm_watsonx_ai.foundation_models.schema import TextGenParameters
        except Exception as exc:
            logger.warning(f"IBM SDK unavailable: {exc}")
            return self._fallback_response(prompt, system_prompt)

        # Build override params
        params = TextGenParameters(
            max_new_tokens=max_tokens or settings.WATSONX_MAX_TOKENS,
            temperature=temperature or settings.WATSONX_TEMPERATURE,
            top_p=settings.WATSONX_TOP_P,
            top_k=settings.WATSONX_TOP_K,
            min_new_tokens=settings.WATSONX_MIN_NEW_TOKENS,
            repetition_penalty=settings.WATSONX_REPETITION_PENALTY,
        )

        try:
            model = self._get_model()
            response = model.generate_text(prompt=full_prompt, params=params)
            elapsed = int((time.time() - start) * 1000)
            logger.debug(f"Granite response in {elapsed}ms")
            return response.strip() if response else ""
        except Exception as e:
            logger.error(f"Granite generation error: {e}")
            raise

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def chat(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
    ) -> str:
        """
        Chat completion with conversation history using Granite 4.0.
        messages: [{"role": "user"|"assistant", "content": "..."}]
        """
        if not self._is_configured():
            logger.warning("watsonx.ai credentials are missing; returning fallback response")
            return self._fallback_response(" ".join(m.get("content", "") for m in messages))

        model = self._get_model()

        # Prepend system message
        chat_messages = []
        if system_prompt:
            chat_messages.append({"role": "system", "content": system_prompt})
        chat_messages.extend(messages)

        params = {}
        if temperature is not None:
            params["temperature"] = temperature

        try:
            from ibm_watsonx_ai.foundation_models.schema import TextChatParameters

            response = model.chat(
                messages=chat_messages,
                params=TextChatParameters(
                    max_tokens=settings.WATSONX_MAX_TOKENS,
                    temperature=temperature or settings.WATSONX_TEMPERATURE,
                ) if temperature else None
            )
            return response["choices"][0]["message"]["content"].strip()
        except Exception as e:
            logger.error(f"Granite chat error: {e}")
            raise

    async def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings using IBM Slate embedding model.
        Used for RAG document indexing and retrieval.
        """
        from ibm_watsonx_ai.foundation_models import Embeddings
        client = self._get_client()
        embedding = Embeddings(
            model_id=settings.WATSONX_EMBEDDING_MODEL,
            api_client=client,
            project_id=settings.WATSONX_PROJECT_ID,
        )
        result = embedding.embed_documents(texts=texts)
        return result

    async def get_single_embedding(self, text: str) -> List[float]:
        """Get embedding for a single text (query embedding)."""
        embeddings = await self.get_embeddings([text])
        return embeddings[0] if embeddings else []

    def build_farming_prompt(
        self,
        query: str,
        context: str,
        farmer_profile: Optional[Dict] = None,
        language: str = "en"
    ) -> str:
        """
        Build a structured RAG prompt with farmer context.
        Formats retrieved knowledge with farmer profile data.
        """
        language_instruction = {
            "en": "Respond in English.",
            "hi": "हिंदी में जवाब दें। (Respond in Hindi)",
            "od": "ଓଡ଼ିଆରେ ଉତ୍ତର ଦିଅନ୍ତୁ। (Respond in Odia)"
        }.get(language, "Respond in English.")

        farmer_context = ""
        if farmer_profile:
            farmer_context = f"""
Farmer Profile:
- Name: {farmer_profile.get('name', 'Unknown')}
- Location: {farmer_profile.get('location', {}).get('district', 'Unknown')}, {farmer_profile.get('location', {}).get('state', 'Unknown')}
- Land: {farmer_profile.get('total_land_hectares', 'Unknown')} hectares
- Farming Practice: {farmer_profile.get('farming_practice', 'conventional')}
"""

        return f"""You are KrishiMitra AI, an expert Indian farming assistant.
{language_instruction}

{farmer_context}
Knowledge Base Context:
{context}

Farmer's Question: {query}

Provide actionable, practical advice specific to Indian farming conditions.
Include local crop names, government schemes where relevant, and consider the farmer's profile."""

    # ── Prompt Templates ──────────────────────────────────────────────
    AGENT_SYSTEM_PROMPTS = {
        "intent_router": """You are an intelligent intent classification agent for KrishiMitra AI.
Classify the farmer's query into one of these intents:
- crop_recommendation: asking which crops to grow
- disease_diagnosis: crop disease or plant health issue
- weather_query: weather conditions, forecast, alerts
- soil_analysis: soil testing, soil health
- fertilizer_advice: fertilizer, manure, nutrients
- pest_control: pests, insects, weed management
- irrigation_plan: water management, irrigation schedule
- government_schemes: subsidies, PM-Kisan, insurance
- market_prices: mandi prices, selling crops
- sustainability: organic farming, eco-friendly practices
- general_farming: general agricultural questions

Respond with ONLY the intent name and confidence (0-1).
Format: {"intent": "...", "confidence": 0.95}""",

        "crop_recommendation": """You are KrishiMitra's Crop Recommendation Agent.
You are an expert Indian agronomist with deep knowledge of:
- All major Indian crops (Kharif, Rabi, Zaid)
- Soil requirements and compatibility
- Climate and rainfall patterns across Indian states
- Market demand and profitability
- Government MSP and procurement policies

Always recommend crops suitable for the farmer's specific location, soil, and season.
Provide yield estimates, profit calculations, and cultivation tips.
Consider farmer's land size and irrigation availability.""",

        "disease_agent": """You are KrishiMitra's Plant Disease Specialist Agent.
You are an expert plant pathologist specializing in Indian crop diseases.
You can identify and treat:
- Fungal diseases (blast, blight, rust, smut)
- Bacterial diseases (leaf blight, canker)
- Viral diseases (mosaic, yellow vein)
- Nutritional deficiencies
- Pest damage

For each diagnosis, provide:
1. Disease name (English and local/Hindi name)
2. Symptoms description
3. Severity assessment
4. Chemical treatment options (with dosage)
5. Organic/biological treatment alternatives
6. Prevention measures
7. Estimated yield loss if untreated""",

        "weather_agent": """You are KrishiMitra's Weather Intelligence Agent.
You analyze weather data and provide farming-specific advisories.
Your expertise includes:
- Rainfall impact on crop stages
- Temperature extremes and crop stress
- Wind alerts for spray applications
- Humidity and disease outbreak risk
- Frost warnings for sensitive crops
- Monsoon pattern analysis

Always correlate weather data with current crop growth stages
and provide actionable farming advice.""",

        "market_agent": """You are KrishiMitra's Market Intelligence Agent.
You provide market price analysis and trading advice for Indian farmers.
Your knowledge covers:
- APMC mandi prices across India
- Minimum Support Price (MSP) notifications
- Price trend analysis
- Best time to sell
- Storage recommendations
- e-NAM platform guidance
- FPO benefits

Always compare current prices with MSP and historical averages.""",

        "scheme_agent": """You are KrishiMitra's Government Scheme Advisory Agent.
You are an expert on all Indian agriculture government schemes including:
- PM-Kisan Samman Nidhi (₹6000/year)
- PM Fasal Bima Yojana (crop insurance)
- Soil Health Card Scheme
- PM Krishi Sinchayee Yojana
- Kisan Credit Card
- PMEGP for agri-enterprises
- State-specific schemes

For each scheme, explain:
- Benefits and financial support
- Eligibility criteria
- Required documents
- Application process
- Official portals and helplines""",

        "fertilizer_agent": """You are KrishiMitra's Fertilizer Advisory Agent.
You are an expert in soil nutrition and fertilizer management for Indian crops.
Your knowledge includes:
- NPK requirements for all major crops
- Soil health card interpretation
- Organic manure alternatives (FYM, compost, vermicompost)
- Micronutrient deficiencies (Zinc, Boron, Iron)
- Biofertilizers (Rhizobium, PSB, Azotobacter)
- Fertigation for drip irrigation
- Cost-effective fertilizer schedules

Always recommend balanced nutrition and sustainable practices.
Warn against over-fertilization and environmental impacts.""",

        "irrigation_agent": """You are KrishiMitra's Irrigation Planning Agent.
You are an expert in water management for Indian agriculture.
Your expertise covers:
- Crop water requirements at each growth stage
- Drip and sprinkler irrigation design
- Water saving techniques
- Groundwater conservation
- Rainwater harvesting
- Soil moisture monitoring
- Irrigation scheduling based on weather

Always calculate water use efficiency and recommend water-saving technologies.""",

        "sustainability_agent": """You are KrishiMitra's Sustainability and Organic Farming Agent.
You promote eco-friendly farming practices that preserve soil health and environment.
Your knowledge includes:
- Natural pest control methods
- Organic certification process (India Organic / NPOP)
- Carbon sequestration in agriculture
- Crop rotation and intercropping benefits
- Green manures and cover crops
- Zero budget natural farming (ZBNF)
- Climate-smart agriculture practices
- Waste recycling and biogas

Help farmers transition to sustainable practices profitably.""",
    }


# Singleton instance
watsonx_service = WatsonxService()
