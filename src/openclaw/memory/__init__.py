"""Memory system for OpenClaw."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class Memory(BaseModel):
    """A memory entry with content, metadata and optional embedding."""

    id: str
    content: str
    embedding: Optional[List[float]] = Field(default=None)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime
    source: str


class MemoryQuery(BaseModel):
    """Query for semantic search over memories."""

    query: str
    filters: Dict[str, Any] = Field(default_factory=dict)
    top_k: int = 5
    threshold: float = 0.0


class MemoryResult(BaseModel):
    memory: Memory
    score: float
    rank: int


class MemoryStore(ABC):
    """Abstract interface for memory storage backends."""

    @abstractmethod
    async def add(self, memory: Memory) -> None:
        """Store a memory entry."""
        raise NotImplementedError

    @abstractmethod
    async def get(self, id: str) -> Memory | None:
        """Retrieve a memory by its id."""
        raise NotImplementedError

    @abstractmethod
    async def delete(self, id: str) -> bool:
        """Delete a memory by its id. Returns True if deleted."""
        raise NotImplementedError

    @abstractmethod
    async def search(self, query: MemoryQuery) -> List[MemoryResult]:
        """Perform a semantic search over memories."""
        raise NotImplementedError

    @abstractmethod
    async def clear(self) -> None:
        """Remove all memories from the store."""
        raise NotImplementedError

    @abstractmethod
    async def close(self) -> None:
        """Clean up resources if needed."""
        raise NotImplementedError


class InMemoryStore(MemoryStore):
    """Simple in-memory implementation of MemoryStore for testing."""

    def __init__(self) -> None:
        self._store: Dict[str, Memory] = {}

    async def add(self, memory: Memory) -> None:
        self._store[memory.id] = memory

    async def get(self, id: str) -> Memory | None:
        return self._store.get(id)

    async def delete(self, id: str) -> bool:
        if id in self._store:
            del self._store[id]
            return True
        return False

    async def search(self, query: MemoryQuery) -> List[MemoryResult]:
        if not self._store:
            return []

        q_tokens = set(query.query.lower().split()) if query.query else set()
        results: List[tuple[Memory, float]] = []

        for mem in self._store.values():
            content_tokens = set(mem.content.lower().split())
            common = len(q_tokens & content_tokens) if q_tokens else 0
            score = 0.0
            if q_tokens:
                score = common / max(len(q_tokens), 1)

            if query.filters:
                boost = 0.0
                for k, v in query.filters.items():
                    if mem.metadata.get(k) == v:
                        boost += 0.2
                score += boost

            if score >= query.threshold:
                results.append((mem, score))

        results.sort(key=lambda pair: pair[1], reverse=True)
        top = results[: max(0, query.top_k)]
        memory_results: List[MemoryResult] = [MemoryResult(memory=m, score=s, rank=i+1) for i, (m, s) in enumerate(top)]
        return memory_results

    async def clear(self) -> None:
        self._store.clear()

    async def close(self) -> None:
        pass
