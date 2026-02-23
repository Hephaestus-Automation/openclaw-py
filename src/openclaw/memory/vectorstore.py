"""Vector store implementation using ChromaDB."""

from __future__ import annotations

import os
from typing import Any

from openclaw.memory import Memory, MemoryQuery, MemoryResult, MemoryStore


class ChromaVectorStore(MemoryStore):
    """Vector store implementation using ChromaDB."""

    def __init__(
        self,
        collection_name: str = "openclaw_memories",
        persist_directory: str | None = None,
        embedding_provider: Any | None = None,
    ) -> None:
        self._collection_name = collection_name
        self._persist_directory = persist_directory
        self._embedding_provider = embedding_provider
        self._client = None
        self._collection = None

    def _get_client(self):
        if self._client is None:
            try:
                import chromadb
                from chromadb.config import Settings
            except ImportError:
                raise ImportError("chromadb package required for ChromaVectorStore")

            if self._persist_directory:
                os.makedirs(self._persist_directory, exist_ok=True)
                self._client = chromadb.Client(
                    Settings(
                        chroma_db_impl="duckdb+parquet",
                        persist_directory=self._persist_directory,
                    )
                )
            else:
                self._client = chromadb.Client()

        return self._client

    def _get_collection(self):
        if self._collection is None:
            client = self._get_client()
            self._collection = client.get_or_create_collection(
                name=self._collection_name,
                metadata={"hnsw:space": "cosine"},
            )
        return self._collection

    async def add(self, memory: Memory) -> None:
        collection = self._get_collection()

        embedding = memory.embedding
        if embedding is None and self._embedding_provider is not None:
            embedding = self._embedding_provider.embed(memory.content)

        if embedding is None:
            raise ValueError("Memory must have embedding or embedding_provider must be set")

        collection.add(
            ids=[memory.id],
            embeddings=[embedding],
            documents=[memory.content],
            metadatas=[
                {
                    **memory.metadata,
                    "source": memory.source,
                    "timestamp": memory.timestamp.isoformat(),
                }
            ],
        )

        if self._persist_directory and hasattr(self._client, "persist"):
            self._client.persist()

    async def get(self, id: str) -> Memory | None:
        collection = self._get_collection()

        try:
            result = collection.get(ids=[id])
        except Exception:
            return None

        if not result["ids"]:
            return None

        metadata = result["metadatas"][0] if result["metadatas"] else {}
        timestamp_str = metadata.pop("timestamp", None)
        source = metadata.pop("source", "unknown")

        from datetime import datetime

        return Memory(
            id=result["ids"][0],
            content=result["documents"][0],
            embedding=result["embeddings"][0] if result["embeddings"] else None,
            metadata=metadata,
            timestamp=datetime.fromisoformat(timestamp_str) if timestamp_str else datetime.utcnow(),
            source=source,
        )

    async def delete(self, id: str) -> bool:
        collection = self._get_collection()

        try:
            result = collection.get(ids=[id])
            if not result["ids"]:
                return False

            collection.delete(ids=[id])

            if self._persist_directory and hasattr(self._client, "persist"):
                self._client.persist()

            return True
        except Exception:
            return False

    async def search(self, query: MemoryQuery) -> list[MemoryResult]:
        collection = self._get_collection()

        query_embedding = None
        if self._embedding_provider is not None:
            query_embedding = self._embedding_provider.embed(query.query)

        if query_embedding is None:
            results = collection.query(
                query_texts=[query.query],
                n_results=query.top_k,
                where=query.filters if query.filters else None,
            )
        else:
            results = collection.query(
                query_embeddings=[query_embedding],
                n_results=query.top_k,
                where=query.filters if query.filters else None,
            )

        if not results["ids"] or not results["ids"][0]:
            return []

        memory_results = []
        from datetime import datetime

        for i, (memory_id, document, embedding, metadata, distance) in enumerate(
            zip(
                results["ids"][0],
                results["documents"][0],
                results["embeddings"][0] if results["embeddings"] else [None] * len(results["ids"][0]),
                results["metadatas"][0] if results["metadatas"] else [{}] * len(results["ids"][0]),
                results["distances"][0] if results["distances"] else [0.0] * len(results["ids"][0]),
            )
        ):
            score = 1.0 - (distance / 2.0)

            if score < query.threshold:
                continue

            meta = dict(metadata) if metadata else {}
            timestamp_str = meta.pop("timestamp", None)
            source = meta.pop("source", "unknown")

            memory = Memory(
                id=memory_id,
                content=document,
                embedding=embedding,
                metadata=meta,
                timestamp=datetime.fromisoformat(timestamp_str) if timestamp_str else datetime.utcnow(),
                source=source,
            )

            memory_results.append(
                MemoryResult(memory=memory, score=score, rank=i + 1)
            )

        return memory_results

    async def clear(self) -> None:
        collection = self._get_collection()

        results = collection.get()
        if results["ids"]:
            collection.delete(ids=results["ids"])

        if self._persist_directory and hasattr(self._client, "persist"):
            self._client.persist()

    async def close(self) -> None:
        if self._client is not None:
            if hasattr(self._client, "persist"):
                self._client.persist()
            self._collection = None
            self._client = None
