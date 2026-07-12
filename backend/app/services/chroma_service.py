"""
KrishiMitra AI - ChromaDB Vector Store Service
RAG pipeline with IBM Embedding Models
"""
from typing import List, Dict, Any, Optional
from loguru import logger
from app.core.config import settings
from app.services.watsonx_service import watsonx_service

try:
    import chromadb
    from chromadb.config import Settings as ChromaSettings
except Exception:  # pragma: no cover - optional dependency for local demo mode
    chromadb = None
    ChromaSettings = None


class ChromaService:
    """
    Vector store service for RAG (Retrieval-Augmented Generation).
    Uses IBM Slate embeddings + ChromaDB for semantic search.
    """

    def __init__(self):
        self._client = None
        self._collections: Dict[str, Any] = {}

    def _get_client(self):
        if self._client is None:
            if chromadb is None:
                self._client = None
                return None
            try:
                self._client = chromadb.HttpClient(
                    host=settings.CHROMA_HOST,
                    port=settings.CHROMA_PORT,
                    settings=ChromaSettings(anonymized_telemetry=False)
                )
            except Exception:
                try:
                    self._client = chromadb.Client()
                except Exception as exc:
                    logger.warning(f"ChromaDB unavailable: {exc}")
                    self._client = None
        return self._client

    def _get_collection(self, collection_name: str):
        """Get or create a ChromaDB collection."""
        if collection_name not in self._collections:
            client = self._get_client()
            if client is None:
                self._collections[collection_name] = None
                return None
            self._collections[collection_name] = client.get_or_create_collection(
                name=collection_name,
                metadata={"hnsw:space": "cosine"}
            )
        return self._collections[collection_name]

    async def add_documents(
        self,
        collection_name: str,
        documents: List[str],
        metadatas: List[Dict[str, Any]],
        ids: List[str],
    ) -> None:
        """
        Add documents to a ChromaDB collection.
        Generates IBM embeddings for each document.
        """
        if not documents:
            return

        logger.info(f"Embedding {len(documents)} docs into '{collection_name}'")
        try:
            embeddings = await watsonx_service.get_embeddings(documents)
            collection = self._get_collection(collection_name)
            if collection is None:
                logger.warning("ChromaDB is unavailable; skipping document add")
                return
            collection.add(
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids,
            )
            logger.success(f"Added {len(documents)} documents to {collection_name}")
        except Exception as e:
            logger.error(f"ChromaDB add error: {e}")
            # Fallback: use sentence-transformers for local embedding
            await self._add_documents_with_local_embeddings(
                collection_name, documents, metadatas, ids
            )

    async def _add_documents_with_local_embeddings(
        self,
        collection_name: str,
        documents: List[str],
        metadatas: List[Dict[str, Any]],
        ids: List[str],
    ):
        """Fallback to local sentence-transformers embeddings."""
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer("all-MiniLM-L6-v2")
        embeddings = model.encode(documents).tolist()
        collection = self._get_collection(collection_name)
        if collection is None:
            logger.warning("ChromaDB is unavailable; skipping document add")
            return
        collection.add(
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids,
        )

    async def query(
        self,
        collection_name: str,
        query_text: str,
        n_results: int = 5,
        where: Optional[Dict] = None,
    ) -> List[Dict[str, Any]]:
        """
        Semantic search in ChromaDB using query embedding.
        Returns top-k most relevant documents with metadata.
        """
        try:
            query_embedding = await watsonx_service.get_single_embedding(query_text)
            collection = self._get_collection(collection_name)
            if collection is None:
                return []

            kwargs = {
                "query_embeddings": [query_embedding],
                "n_results": n_results,
                "include": ["documents", "metadatas", "distances"],
            }
            if where:
                kwargs["where"] = where

            results = collection.query(**kwargs)

            # Format results
            formatted = []
            if results and results["documents"] and results["documents"][0]:
                for i, doc in enumerate(results["documents"][0]):
                    formatted.append({
                        "content": doc,
                        "metadata": results["metadatas"][0][i],
                        "distance": results["distances"][0][i],
                        "relevance_score": 1 - results["distances"][0][i],
                    })
            return formatted
        except Exception as e:
            logger.error(f"ChromaDB query error: {e}")
            return []

    async def get_farming_context(
        self,
        query: str,
        n_results: int = 5,
        crop: Optional[str] = None
    ) -> str:
        """
        Retrieve farming knowledge for RAG context.
        Formats results as a readable context string.
        """
        where = None
        if crop:
            where = {"crop": {"$eq": crop.lower()}}

        results = await self.query(
            settings.CHROMA_COLLECTION_FARMING,
            query,
            n_results=n_results,
            where=where,
        )

        if not results:
            return "No specific knowledge found. Using general farming expertise."

        context_parts = []
        for i, result in enumerate(results, 1):
            source = result["metadata"].get("source", "Agricultural Manual")
            context_parts.append(
                f"[Source {i}: {source}]\n{result['content']}"
            )

        return "\n\n".join(context_parts)

    async def get_disease_context(self, query: str, crop: Optional[str] = None) -> str:
        """Retrieve disease-specific knowledge for RAG."""
        where = None
        if crop:
            where = {"crop": {"$eq": crop.lower()}}

        results = await self.query(
            settings.CHROMA_COLLECTION_DISEASE,
            query,
            n_results=5,
            where=where,
        )
        return self._format_context(results)

    async def get_scheme_context(self, query: str, state: Optional[str] = None) -> str:
        """Retrieve government scheme information for RAG."""
        results = await self.query(
            settings.CHROMA_COLLECTION_SCHEMES,
            query,
            n_results=5,
        )
        return self._format_context(results)

    def _format_context(self, results: List[Dict]) -> str:
        if not results:
            return ""
        parts = []
        for i, r in enumerate(results, 1):
            source = r["metadata"].get("source", "Unknown")
            parts.append(f"[Reference {i} — {source}]\n{r['content']}")
        return "\n\n".join(parts)

    async def get_collection_count(self, collection_name: str) -> int:
        """Return number of documents in a collection."""
        try:
            col = self._get_collection(collection_name)
            if col is None:
                return 0
            return col.count()
        except Exception:
            return 0


# Singleton instance
chroma_service = ChromaService()
