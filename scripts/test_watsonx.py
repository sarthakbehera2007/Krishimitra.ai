"""
KrishiMitra AI — IBM watsonx.ai Connection Test
Run: python scripts/test_watsonx.py
Tests live connection to IBM Granite 4.0 via watsonx.ai
"""
import asyncio
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

# Load .env
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

from loguru import logger

async def test_granite():
    from app.services.watsonx_service import WatsonxService

    logger.info("🔌 Testing IBM watsonx.ai connection...")
    svc = WatsonxService()

    try:
        response = await svc.generate(
            prompt="You are KrishiMitra AI. In one sentence, what is the best crop to grow in India's kharif season?",
            temperature=0.5,
            max_tokens=100,
        )
        logger.success(f"✅ IBM Granite 4.0 Response:\n{response}")
    except Exception as e:
        logger.error(f"❌ Connection failed: {e}")
        logger.info("Check your WATSONX_API_KEY and WATSONX_PROJECT_ID in .env")

    # Test embeddings
    try:
        emb = await svc.get_embeddings(["Rice cultivation in India"])
        logger.success(f"✅ IBM Slate Embeddings: {len(emb[0])} dimensions")
    except Exception as e:
        logger.warning(f"⚠️  Embedding test failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_granite())
