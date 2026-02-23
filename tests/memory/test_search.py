"""Tests for hybrid search."""

import pytest
from datetime import datetime

from openclaw.memory import Memory, MemoryQuery, InMemoryStore
from openclaw.memory.search import BM25Index, HybridSearcher


class TestBM25Index:
    """Test BM25Index functionality."""

    def test_add_and_search_document(self):
        """Test adding documents and searching."""
        index = BM25Index()
        
        index.add_document("doc1", "Python programming is fun")
        index.add_document("doc2", "JavaScript is also nice")
        index.add_document("doc3", "Python and JavaScript are languages")
        
        results = index.search("Python", top_k=5)
        
        assert len(results) > 0
        assert any(doc_id == "doc1" for doc_id, _ in results)
        assert any(doc_id == "doc3" for doc_id, _ in results)

    def test_search_ranking(self):
        """Test that BM25 ranks documents appropriately."""
        index = BM25Index()
        
        # Document with more occurrences should score higher
        index.add_document("doc1", "Python Python Python")
        index.add_document("doc2", "Python")
        
        results = index.search("Python", top_k=2)
        
        assert len(results) == 2
        # doc1 should be first (more occurrences)
        assert results[0][0] == "doc1"

    def test_remove_document(self):
        """Test removing a document from the index."""
        index = BM25Index()
        
        index.add_document("doc1", "Python programming")
        index.add_document("doc2", "JavaScript programming")
        
        # Remove doc1
        removed = index.remove_document("doc1")
        assert removed is True
        
        results = index.search("Python", top_k=5)
        assert not any(doc_id == "doc1" for doc_id, _ in results)
        
        # Removing again should return False
        removed_again = index.remove_document("doc1")
        assert removed_again is False

    def test_clear(self):
        """Test clearing the index."""
        index = BM25Index()
        
        index.add_document("doc1", "Python programming")
        index.add_document("doc2", "JavaScript programming")
        
        index.clear()
        
        results = index.search("Python", top_k=5)
        assert len(results) == 0


class TestHybridSearcher:
    """Test HybridSearcher functionality."""

    @pytest.mark.asyncio
    async def test_keyword_only_search(self):
        """Test keyword-only search (vector_weight=0)."""
        store = InMemoryStore()
        searcher = HybridSearcher(
            vector_store=store,
            keyword_weight=1.0,
            vector_weight=0.0,
        )
        
        # Index some memories
        memory1 = Memory(
            id="m1",
            content="Python is a great programming language",
            embedding=[0.1] * 384,
            timestamp=datetime.utcnow(),
            source="test",
        )
        memory2 = Memory(
            id="m2",
            content="JavaScript runs in browsers",
            embedding=[0.2] * 384,
            timestamp=datetime.utcnow(),
            source="test",
        )
        
        await store.add(memory1)
        await store.add(memory2)
        await searcher.index_memory(memory1)
        await searcher.index_memory(memory2)
        
        # Search
        query = MemoryQuery(query="Python", top_k=5)
        results = await searcher.search(query)
        
        assert len(results) > 0
        assert any(r.memory.id == "m1" for r in results)

    @pytest.mark.asyncio
    async def test_weight_validation(self):
        """Test that weights must sum to 1.0."""
        store = InMemoryStore()
        
        # Sum = 1.0 should work (no ValueError)
        HybridSearcher(
            vector_store=store,
            keyword_weight=0.5,
            vector_weight=0.5,
        )
        
        # Sum > 1.0 should raise ValueError
        with pytest.raises(ValueError):
            HybridSearcher(
                vector_store=store,
                keyword_weight=0.5,
                vector_weight=0.6,  # Sum = 1.1
            )

    @pytest.mark.asyncio
    async def test_explain(self):
        """Test the explain method."""
        store = InMemoryStore()
        searcher = HybridSearcher(
            vector_store=store,
            keyword_weight=0.5,
            vector_weight=0.5,
        )
        
        memory = Memory(
            id="m1",
            content="Python programming",
            embedding=[0.1] * 384,
            timestamp=datetime.utcnow(),
            source="test",
        )
        
        await store.add(memory)
        await searcher.index_memory(memory)
        
        query = MemoryQuery(query="Python", top_k=5)
        explanation = await searcher.explain(query)
        
        assert "query" in explanation
        assert "keyword_weight" in explanation
        assert "vector_weight" in explanation
        assert "results" in explanation

    @pytest.mark.asyncio
    async def test_remove_from_index(self):
        """Test removing a memory from the keyword index."""
        store = InMemoryStore()
        searcher = HybridSearcher(
            vector_store=store,
            keyword_weight=1.0,  # Use keyword-only to test BM25 removal
            vector_weight=0.0,
        )
        
        memory = Memory(
            id="m1",
            content="Python programming",
            embedding=[0.1] * 384,
            timestamp=datetime.utcnow(),
            source="test",
        )
        
        await store.add(memory)
        await searcher.index_memory(memory)
        
        # Remove from index
        removed = await searcher.remove_from_index("m1")
        assert removed is True
        
        # Should not find in keyword search anymore (keyword_weight=1.0)
        query = MemoryQuery(query="Python", top_k=5)
        results = await searcher.search(query)
        assert not any(r.memory.id == "m1" for r in results)
        
        # Removing again should return False
        removed_again = await searcher.remove_from_index("m1")
        assert removed_again is False

    @pytest.mark.asyncio
    async def test_threshold_filtering(self):
        """Test that threshold filters low scores."""
        store = InMemoryStore()
        searcher = HybridSearcher(
            vector_store=store,
            keyword_weight=1.0,
            vector_weight=0.0,
        )
        
        memory = Memory(
            id="m1",
            content="Python programming",
            embedding=[0.1] * 384,
            timestamp=datetime.utcnow(),
            source="test",
        )
        
        await store.add(memory)
        await searcher.index_memory(memory)
        
        # Search with very high threshold
        query = MemoryQuery(query="completely unrelated", top_k=5, threshold=10.0)
        results = await searcher.search(query)
        
        # Should not return results due to threshold
        assert len(results) == 0
