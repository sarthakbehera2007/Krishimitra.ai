"""
KrishiMitra AI - Seed RAG Knowledge Base
Run: python scripts/setup_rag.py
Populates ChromaDB with ICAR, KVK, and government scheme documents.
"""
import asyncio
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app.rag.knowledge_base import seed_knowledge_base
from loguru import logger


async def main():
    logger.info("🌾 Setting up KrishiMitra RAG Knowledge Base...")
    await seed_knowledge_base()
    logger.success("✅ Knowledge base seeded successfully!")


if __name__ == "__main__":
    asyncio.run(main())
