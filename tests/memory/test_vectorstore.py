"""Tests for vector store."""
import pytest
# Skip all tests if chromadb is not installed
chromadb = pytest.importorskip("chromadb", reason="chromadb not installed")
import os
from datetime import datetime
from unittest.mock import MagicMock
from openclaw.memory.vectorstore import ChromaVectorStore


class TestChromaVectorStore:
    """Test ChromaVectorStore functionality."""

    def test_store_is_memory_store(self):
        """Test that ChromaVectorStore is a MemoryStore."""
        from openclaw.memory import MemoryStore
        assert issubclass(ChromaVectorStore, MemoryStore)

    @pytest.mark.asyncio
    async def test_add_and_get_memory(self):
        """Test adding and retrieving a memory."""
        store = ChromaVectorStore(collection_name="test_add_get")
        
        memory = Memory(
            id="test-1",
            content="This is a test memory",
            embedding=[0.1] * 384,
            metadata={"tag": "test"},
            timestamp=datetime.utcnow(),
            source="test",
        )
        
        await store.add(memory)
        
        retrieved = await store.get("test-1")
        assert retrieved is not None
        assert retrieved.id == "test-1"
        assert retrieved.content == "This is a test memory"
        assert retrieved.metadata.get("tag") == "test"

    @pytest.mark.asyncio
    async def test_get_nonexistent_memory(self):
        """Test retrieving a non-existent memory."""
        store = ChromaVectorStore(collection_name="test_nonexistent")
        
        result = await store.get("does-not-exist")
        assert result is None

    @pytest.mark.asyncio
    async def test_delete_memory(self):
        """Test deleting a memory."""
        store = ChromaVectorStore(collection_name="test_delete")
        
        memory = Memory(
            id="test-delete",
            content="Memory to delete",
            embedding=[0.2] * 384,
            timestamp=datetime.utcnow(),
            source="test",
        )
        
        await store.add(memory)
        
        # Delete should return True
        deleted = await store.delete("test-delete")
        assert deleted is True
        
        # Should not be found after delete
        retrieved = await store.get("test-delete")
        assert retrieved is None
        
        # Deleting again should return False
        deleted_again = await store.delete("test-delete")
        assert deleted_again is False

    @pytest.mark.asyncio
    async def test_search_similarity(self):
        """Test similarity search."""
        store = ChromaVectorStore(collection_name="test_search")
        
        # Add some memories with different embeddings
        memories = [
            Memory(
                id=f"doc-{i}",
                content=f"Document {i} about Python programming",
                embedding=[0.1 + (i * 0.01)] * 384,
                timestamp=datetime.utcnow(),
                source="test",
            )
            for i in range(5)
        ]
        
        for memory in memories:
            await store.add(memory)
        
        # Search with similar embedding to doc-0
        query = MemoryQuery(
            query="Python programming",
            top_k=3,
            threshold=0.0,
        )
        
        results = await store.search(query)
        
        # Should return results
        assert len(results) > 0
        assert all(isinstance(r, MemoryResult) for r in results)
        assert all(r.score >= 0.0 for r in results)

    @pytest.mark.asyncio
    async def test_search_with_filters(self):
        """Test search with metadata filters."""
        store = ChromaVectorStore(collection_name="test_filters")
        
        # Add memories with different metadata
        for i in range(3):
            memory = Memory(
                id=f"filtered-{i}",
                content=f"Content {i}",
                embedding=[0.1 + (i * 0.05)] * 384,
                metadata={"category": "A" if i < 2 else "B"},
                timestamp=datetime.utcnow(),
                source="test",
            )
            await store.add(memory)
        
        # Search with filter
        query = MemoryQuery(
            query="Content",
            filters={"category": "A"},
            top_k=10,
            threshold=0.0,
        )
        
        results = await store.search(query)
        
        # Should only return memories with category A
        assert len(results) == 2
        for result in results:
            assert result.memory.metadata.get("category") == "A"

    @pytest.mark.asyncio
    async def test_clear(self):
        """Test clearing all memories."""
        store = ChromaVectorStore(collection_name="test_clear")
        
        # Add some memories
        for i in range(3):
            memory = Memory(
                id=f"clear-{i}",
                content=f"Clear me {i}",
                embedding=[0.1] * 384,
                timestamp=datetime.utcnow(),
                source="test",
            )
            await store.add(memory)
        
        # Clear all
        await store.clear()
        
        # Should not find any
        for i in range(3):
            retrieved = await store.get(f"clear-{i}")
            assert retrieved is None

    @pytest.mark.asyncio
    async def test_persistence(self):
        """Test that data persists to disk."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create store with persistence
            store1 = ChromaVectorStore(
                collection_name="test_persist",
                persist_directory=tmpdir,
            )
            
            memory = Memory(
                id="persist-test",
                content="This should persist",
                embedding=[0.5] * 384,
                timestamp=datetime.utcnow(),
                source="test",
            )
            
            await store1.add(memory)
            await store1.close()
            
            # Create new store instance pointing to same directory
            store2 = ChromaVectorStore(
                collection_name="test_persist",
                persist_directory=tmpdir,
            )
            
            retrieved = await store2.get("persist-test")
            assert retrieved is not None
            assert retrieved.content == "This should persist"

    @pytest.mark.asyncio
    async def test_with_embedding_provider(self):
        """Test using embedding provider."""
        mock_provider = MagicMock()
        mock_provider.embed.return_value = [0.3] * 384
        
        store = ChromaVectorStore(
            collection_name="test_provider",
            embedding_provider=mock_provider,
        )
        
        # Memory without embedding - should use provider
        memory = Memory(
            id="no-embedding",
            content="Generate embedding for me",
            embedding=None,
            timestamp=datetime.utcnow(),
            source="test",
        )
        
        await store.add(memory)
        
        # Provider should have been called
        mock_provider.embed.assert_called_once_with("Generate embedding for me")
        
        # Retrieved memory should have embedding
        retrieved = await store.get("no-embedding")
        assert retrieved is not None
        assert retrieved.embedding is not None

    @pytest.mark.asyncio
    async def test_search_uses_embedding_provider(self):
        """Test that search uses embedding provider for query."""
        mock_provider = MagicMock()
        mock_provider.embed.return_value = [0.1] * 384
        
        store = ChromaVectorStore(
            collection_name="test_search_provider",
            embedding_provider=mock_provider,
        )
        
        # Add a memory
        memory = Memory(
            id="searchable",
            content="Searchable content",
            embedding=[0.1] * 384,
            timestamp=datetime.utcnow(),
            source="test",
        )
        await store.add(memory)
        
        # Search should use provider
        query = MemoryQuery(query="test query", top_k=5)
        results = await store.search(query)
        
        # Provider should have been called for query embedding
        mock_provider.embed.assert_called_with("test query")
