"""
KrishiMitra AI - Base Agent
Abstract base class for all 13 autonomous agents
"""
import time
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from loguru import logger
from app.services.watsonx_service import watsonx_service
from app.services.chroma_service import chroma_service


class BaseAgent(ABC):
    """
    Abstract base class for all KrishiMitra agents.
    Provides common functionality: LLM calls, RAG retrieval, logging.
    """

    def __init__(self, agent_name: str, agent_description: str):
        self.agent_name = agent_name
        self.agent_description = agent_description
        self.system_prompt = watsonx_service.AGENT_SYSTEM_PROMPTS.get(
            agent_name.lower().replace(" ", "_"), ""
        )

    @abstractmethod
    async def process(
        self,
        query: str,
        farmer_profile: Optional[Dict] = None,
        context: Optional[Dict] = None,
        language: str = "en",
    ) -> Dict[str, Any]:
        """
        Process a farmer query and return structured response.
        Must be implemented by each agent.
        """
        ...

    async def _generate_with_rag(
        self,
        query: str,
        collection_name: str,
        farmer_profile: Optional[Dict] = None,
        language: str = "en",
        additional_context: str = "",
        n_results: int = 5,
    ) -> str:
        """
        Generate a response using RAG:
        1. Retrieve relevant documents from ChromaDB
        2. Build enriched prompt with farmer context
        3. Call IBM Granite 4.0 for final response
        """
        # Step 1: Retrieve knowledge base context
        rag_context = await chroma_service.get_farming_context(
            query=query,
            n_results=n_results,
        )

        # Step 2: Combine with any additional context
        full_context = rag_context
        if additional_context:
            full_context = f"{additional_context}\n\n{rag_context}"

        # Step 3: Build the prompt
        prompt = watsonx_service.build_farming_prompt(
            query=query,
            context=full_context,
            farmer_profile=farmer_profile,
            language=language,
        )

        # Step 4: Call Granite 4.0
        response = await watsonx_service.generate(
            prompt=prompt,
            system_prompt=self.system_prompt,
        )
        return response

    async def _llm_call(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> str:
        """Direct LLM call without RAG."""
        return await watsonx_service.generate(
            prompt=prompt,
            system_prompt=self.system_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    def _build_response(
        self,
        response_text: str,
        intent: str,
        data: Optional[Dict] = None,
        sources: Optional[List[str]] = None,
        confidence: float = 0.85,
        follow_up_questions: Optional[List[str]] = None,
        processing_time_ms: int = 0,
    ) -> Dict[str, Any]:
        """Build standardized agent response."""
        return {
            "agent_name": self.agent_name,
            "intent": intent,
            "response": response_text,
            "data": data or {},
            "confidence": confidence,
            "sources": sources or [],
            "follow_up_questions": follow_up_questions or [],
            "processing_time_ms": processing_time_ms,
        }

    async def _log_execution(
        self,
        farmer_id: str,
        query: str,
        response: Dict,
        processing_time_ms: int,
    ):
        """Log agent execution to MongoDB for analytics."""
        try:
            from app.db.mongodb import get_collection, Collections
            collection = get_collection(Collections.AGENT_LOGS)
            await collection.insert_one({
                "farmer_id": farmer_id,
                "agent_name": self.agent_name,
                "query": query,
                "intent": response.get("intent"),
                "confidence": response.get("confidence"),
                "processing_time_ms": processing_time_ms,
                "created_at": __import__("datetime").datetime.utcnow(),
            })
        except Exception as e:
            logger.warning(f"Failed to log agent execution: {e}")
