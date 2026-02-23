from __future__ import annotations

import os
import time
import hashlib
from abc import ABC, abstractmethod
from collections import OrderedDict
from typing import List, Optional


class EmbeddingCache:
    """Simple LRU embedding cache.

    - Key is a hash of the input text (string).
    - Value is the embedding represented as a list[float].
    - Max size is configurable.
    """

    def __init__(self, max_size: int = 1024) -> None:
        self.max_size = max_size
        self._store: "OrderedDict[str, List[float]]" = OrderedDict()

    def _hash(self, text: str) -> str:
        # Use a stable hash for caching
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    def get(self, text: str) -> Optional[List[float]]:
        key = self._hash(text)
        if key in self._store:
            # Move to end to mark as recently used
            self._store.move_to_end(key)
            return self._store[key]
        return None

    def put(self, text: str, embedding: List[float]) -> None:
        key = self._hash(text)
        self._store[key] = embedding
        self._store.move_to_end(key)
        self._trim()

    def _trim(self) -> None:
        while len(self._store) > self.max_size:
            self._store.popitem(last=False)

    # Convenience helpers for tests or external usage
    def clear(self) -> None:
        self._store.clear()


class EmbeddingProvider(ABC):
    """Abstract base class for embedding providers."""

    @abstractmethod
    def embed(self, text: str) -> List[float]:
        """Embed a single piece of text."""
        raise NotImplementedError

    @abstractmethod
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Embed a batch of texts."""
        raise NotImplementedError

    @abstractmethod
    def dimensions(self) -> int:
        """Return embedding dimensionality."""
        raise NotImplementedError

    @abstractmethod
    def model_name(self) -> str:
        """Return the provider model identifier."""
        raise NotImplementedError


class OpenAIEmbeddingProvider(EmbeddingProvider):
    """OpenAI embedding provider using the Embeddings API.

    - Supports API key via constructor or OPENAI_API_KEY env var.
    - Caches results to avoid redundant API calls.
    - Basic exponential backoff on rate limits/errors.
    """

    def __init__(
        self,
        model: str = "text-embedding-3-small",
        api_key: Optional[str] = None,
        cache: Optional[EmbeddingCache] = None,
        max_retries: int = 5,
        backoff_base: float = 0.5,
    ) -> None:
        self._model = model
        self._api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self._cache = cache or EmbeddingCache()
        self._max_retries = max_retries
        self._backoff_base = backoff_base

        # lazy import to avoid import-time dependencies in tests
        self._openai = None

    def _ensure_openai(self):
        if self._openai is None:
            import openai  # type: ignore

            if self._api_key:
                openai.api_key = self._api_key
            self._openai = openai
        return self._openai

    def model_name(self) -> str:
        return self._model

    def dimensions(self) -> int:
        # Heuristic based on common model sizes
        if self._model == "text-embedding-3-large":
            return 1536
        return 384

    def embed(self, text: str) -> List[float]:
        cached = self._cache.get(text)
        if cached is not None:
            return cached
        embedding = self.embed_batch([text])[0]
        return embedding

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        # Build list of texts that are not cached
        results: List[List[float]] = []
        to_fetch: List[str] = []
        for t in texts:
            cached = self._cache.get(t)
            if cached is not None:
                results.append(cached)
            else:
                to_fetch.append(t)

        if to_fetch:
            embeddings = self._call_openai(to_fetch)
            # Store in cache and place into the results at the correct positions
            for t, emb in zip(to_fetch, embeddings):
                self._cache.put(t, emb)
            # Rebuild final results preserving input order
            # Map text -> embedding for the new ones
            text_to_emb = {t: emb for t, emb in zip(to_fetch, embeddings)}
            final: List[List[float]] = []
            for t in texts:
                if t in text_to_emb:
                    final.append(text_to_emb[t])
                else:
                    # Fallback to cached value if present
                    cached = self._cache.get(t)
                    final.append(cached if cached is not None else [])
            results = final

        return results

    def _call_openai(self, texts: List[str]) -> List[List[float]]:
        openai_module = self._ensure_openai()
        # Build a robust retry loop with exponential backoff
        for attempt in range(self._max_retries):
            try:
                resp = openai_module.Embedding.create(
                    input=texts, model=self._model  # type: ignore[arg-type]
                )
                embeddings = [item["embedding"] for item in resp["data"]]  # type: ignore[index]
                return [list(map(float, vec)) for vec in embeddings]
            except Exception as exc:
                # Simple exponential backoff on any error
                if attempt == self._max_retries - 1:
                    raise
                sleep_sec = self._backoff_base * (2 ** attempt)
                time.sleep(sleep_sec)

        # Should never reach here
        return []

    # Async helpers (optional, not strictly required by tests, but provided for API parity)
    async def embed_async(self, text: str) -> List[float]:
        return self.embed(text)

    async def embed_batch_async(self, texts: List[str]) -> List[List[float]]:
        return self.embed_batch(texts)


class SentenceTransformerProvider(EmbeddingProvider):
    """Embedding provider backed by sentence-transformers models (local).

    - Model is lazily loaded on first use to avoid import-time costs.
    - Supports batch embedding.
    """

    def __init__(self, model_name: str = "all-MiniLM-L6-v2", cache: Optional[EmbeddingCache] = None) -> None:
        self._model_name = model_name
        self._model = None  # type: Optional[object]
        self._cache = cache or EmbeddingCache()

    def model_name(self) -> str:
        return self._model_name

    def dimensions(self) -> int:
        self._ensure_model()
        if hasattr(self._model, "get_sentence_embedding_dimension"):
            try:
                return int(self._model.get_sentence_embedding_dimension())  # type: ignore
            except Exception:
                pass
        # Fallback to common default
        return 384

    def embed(self, text: str) -> List[float]:
        return self.embed_batch([text])[0]

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        results: List[List[float]] = []
        to_encode: List[str] = []
        for t in texts:
            cached = self._cache.get(t)
            if cached is not None:
                results.append(cached)
            else:
                to_encode.append(t)

        if to_encode:
            self._ensure_model()
            embeddings = self._model.encode(to_encode)  # type: ignore
            # Ensure list[str] -> List[float]
            for t, vec in zip(to_encode, embeddings):
                emb = list(vec.astype(float)) if hasattr(vec, "astype") else list(vec)  # type: ignore
                self._cache.put(t, emb)  # cache by text
                results.append(emb)

        return results

    def _ensure_model(self) -> None:
        if self._model is not None:
            return
        try:
            from sentence_transformers import SentenceTransformer  # type: ignore

            self._model = SentenceTransformer(self._model_name)
        except Exception as exc:
            raise ImportError(
                "sentence-transformers is not installed or failed to load the model"
            ) from exc
