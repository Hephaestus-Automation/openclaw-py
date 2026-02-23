"""Hybrid search combining BM25 keyword search with vector similarity."""

from __future__ import annotations

import math
from collections import defaultdict
from typing import Any

from openclaw.memory import Memory, MemoryQuery, MemoryResult, MemoryStore


class BM25Index:
    """Simple in-memory BM25 index for keyword search."""

    def __init__(self, k1: float = 1.5, b: float = 0.75) -> None:
        self.k1 = k1
        self.b = b
        self._documents: dict[str, str] = {}
        self._doc_lengths: dict[str, int] = {}
        self._term_freqs: dict[str, dict[str, int]] = defaultdict(dict)
        self._doc_count = 0
        self._avg_doc_length = 0.0
        self._idf_cache: dict[str, float] = {}

    def add_document(self, doc_id: str, text: str) -> None:
        """Add a document to the index."""
        tokens = self._tokenize(text)
        self._documents[doc_id] = text
        self._doc_lengths[doc_id] = len(tokens)

        for token in tokens:
            self._term_freqs[token][doc_id] = self._term_freqs[token].get(doc_id, 0) + 1

        self._doc_count += 1
        total_length = sum(self._doc_lengths.values())
        self._avg_doc_length = total_length / self._doc_count if self._doc_count > 0 else 0.0
        self._idf_cache.clear()

    def remove_document(self, doc_id: str) -> bool:
        """Remove a document from the index."""
        if doc_id not in self._documents:
            return False

        text = self._documents[doc_id]
        tokens = self._tokenize(text)

        for token in tokens:
            if doc_id in self._term_freqs[token]:
                del self._term_freqs[token][doc_id]
                if not self._term_freqs[token]:
                    del self._term_freqs[token]

        del self._documents[doc_id]
        del self._doc_lengths[doc_id]

        self._doc_count -= 1
        if self._doc_count > 0:
            total_length = sum(self._doc_lengths.values())
            self._avg_doc_length = total_length / self._doc_count
        else:
            self._avg_doc_length = 0.0

        self._idf_cache.clear()
        return True

    def search(self, query: str, top_k: int = 10) -> list[tuple[str, float]]:
        """Search for documents matching the query."""
        query_tokens = self._tokenize(query)
        if not query_tokens:
            return []

        scores: dict[str, float] = defaultdict(float)

        for token in query_tokens:
            idf = self._compute_idf(token)
            for doc_id, tf in self._term_freqs.get(token, {}).items():
                doc_length = self._doc_lengths[doc_id]
                numerator = tf * (self.k1 + 1)
                denominator = tf + self.k1 * (1 - self.b + self.b * (doc_length / self._avg_doc_length))
                scores[doc_id] += idf * (numerator / denominator)

        sorted_results = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return sorted_results[:top_k]

    def _tokenize(self, text: str) -> list[str]:
        """Simple tokenization."""
        return text.lower().split()

    def _compute_idf(self, term: str) -> float:
        """Compute IDF for a term."""
        if term in self._idf_cache:
            return self._idf_cache[term]

        doc_freq = len(self._term_freqs.get(term, {}))
        if doc_freq == 0:
            return 0.0

        idf = math.log((self._doc_count - doc_freq + 0.5) / (doc_freq + 0.5) + 1.0)
        self._idf_cache[term] = idf
        return idf

    def clear(self) -> None:
        """Clear the index."""
        self._documents.clear()
        self._doc_lengths.clear()
        self._term_freqs.clear()
        self._doc_count = 0
        self._avg_doc_length = 0.0
        self._idf_cache.clear()


class HybridSearcher:
    """Hybrid search combining BM25 keyword search with vector similarity."""

    def __init__(
        self,
        vector_store: MemoryStore,
        keyword_weight: float = 0.3,
        vector_weight: float = 0.7,
        fusion_strategy: str = "weighted_sum",
    ) -> None:
        if abs(keyword_weight + vector_weight - 1.0) > 0.01:
            raise ValueError("keyword_weight + vector_weight must equal 1.0")

        self._vector_store = vector_store
        self._keyword_weight = keyword_weight
        self._vector_weight = vector_weight
        self._fusion_strategy = fusion_strategy
        self._bm25_index = BM25Index()

    async def index_memory(self, memory: Memory) -> None:
        """Index a memory for keyword search."""
        self._bm25_index.add_document(memory.id, memory.content)

    async def remove_from_index(self, memory_id: str) -> bool:
        """Remove a memory from the keyword index."""
        return self._bm25_index.remove_document(memory_id)

    async def search(self, query: MemoryQuery) -> list[MemoryResult]:
        """Perform hybrid search."""
        keyword_results = self._bm25_index.search(query.query, top_k=query.top_k * 2)
        keyword_scores = {doc_id: score for doc_id, score in keyword_results}

        vector_results = await self._vector_store.search(query)
        vector_scores = {r.memory.id: r.score for r in vector_results}

        all_ids = set(keyword_scores.keys()) | set(vector_scores.keys())

        if self._fusion_strategy == "weighted_sum":
            combined_scores = self._weighted_sum_fusion(all_ids, keyword_scores, vector_scores)
        elif self._fusion_strategy == "reciprocal_rank":
            combined_scores = self._reciprocal_rank_fusion(all_ids, keyword_results, vector_results)
        else:
            combined_scores = self._weighted_sum_fusion(all_ids, keyword_scores, vector_scores)

        sorted_ids = sorted(combined_scores.items(), key=lambda x: x[1], reverse=True)

        results = []
        rank = 1
        for memory_id, score in sorted_ids[: query.top_k]:
            if score < query.threshold:
                continue

            memory = await self._vector_store.get(memory_id)
            if memory:
                results.append(MemoryResult(memory=memory, score=score, rank=rank))
                rank += 1

        return results

    def _weighted_sum_fusion(
        self,
        all_ids: set[str],
        keyword_scores: dict[str, float],
        vector_scores: dict[str, float],
    ) -> dict[str, float]:
        """Fuse scores using weighted sum."""
        combined: dict[str, float] = {}

        max_keyword = max(keyword_scores.values()) if keyword_scores else 1.0
        max_vector = max(vector_scores.values()) if vector_scores else 1.0

        for memory_id in all_ids:
            # When weight is 0, only include memories that have scores from the other source
            if self._keyword_weight == 0.0:
                if memory_id not in vector_scores:
                    continue
            elif self._vector_weight == 0.0:
                if memory_id not in keyword_scores:
                    continue

            keyword_score = keyword_scores.get(memory_id, 0.0) / max_keyword
            vector_score = vector_scores.get(memory_id, 0.0) / max_vector

            combined[memory_id] = (
                self._keyword_weight * keyword_score
                + self._vector_weight * vector_score
            )

        return combined

    def _reciprocal_rank_fusion(
        self,
        all_ids: set[str],
        keyword_results: list[tuple[str, float]],
        vector_results: list[MemoryResult],
    ) -> dict[str, float]:
        """Fuse scores using reciprocal rank fusion."""
        combined: dict[str, float] = {}
        k = 60

        keyword_ranks = {doc_id: rank + 1 for rank, (doc_id, _) in enumerate(keyword_results)}
        vector_ranks = {r.memory.id: r.rank for r in vector_results}

        for memory_id in all_ids:
            keyword_rank = keyword_ranks.get(memory_id, len(keyword_results) + 1)
            vector_rank = vector_ranks.get(memory_id, len(vector_results) + 1)

            rrf_score = 1.0 / (k + keyword_rank) + 1.0 / (k + vector_rank)
            combined[memory_id] = rrf_score

        return combined

    async def explain(self, query: MemoryQuery) -> dict[str, Any]:
        """Explain the search scores for debugging."""
        keyword_results = self._bm25_index.search(query.query, top_k=query.top_k * 2)
        keyword_scores = {doc_id: score for doc_id, score in keyword_results}

        vector_results = await self._vector_store.search(query)
        vector_scores = {r.memory.id: r.score for r in vector_results}

        max_keyword = max(keyword_scores.values()) if keyword_scores else 1.0
        max_vector = max(vector_scores.values()) if vector_scores else 1.0

        all_ids = set(keyword_scores.keys()) | set(vector_scores.keys())
        explanations = []

        for memory_id in all_ids:
            keyword_score = keyword_scores.get(memory_id, 0.0)
            vector_score = vector_scores.get(memory_id, 0.0)

            normalized_keyword = keyword_score / max_keyword
            normalized_vector = vector_score / max_vector

            combined_score = (
                self._keyword_weight * normalized_keyword
                + self._vector_weight * normalized_vector
            )

            memory = await self._vector_store.get(memory_id)
            if memory:
                explanations.append({
                    "memory_id": memory_id,
                    "content": memory.content[:100] + "..." if len(memory.content) > 100 else memory.content,
                    "keyword_score": keyword_score,
                    "normalized_keyword": normalized_keyword,
                    "vector_score": vector_score,
                    "normalized_vector": normalized_vector,
                    "combined_score": combined_score,
                    "keyword_contribution": self._keyword_weight * normalized_keyword,
                    "vector_contribution": self._vector_weight * normalized_vector,
                })

        explanations.sort(key=lambda x: x["combined_score"], reverse=True)

        return {
            "query": query.query,
            "keyword_weight": self._keyword_weight,
            "vector_weight": self._vector_weight,
            "fusion_strategy": self._fusion_strategy,
            "total_memories_considered": len(all_ids),
            "results": explanations[: query.top_k],
        }

    def clear_index(self) -> None:
        """Clear the keyword index."""
        self._bm25_index.clear()
