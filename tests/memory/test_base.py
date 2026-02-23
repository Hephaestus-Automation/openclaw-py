import pytest
from datetime import datetime
from typing import List

from openclaw.memory import Memory, MemoryQuery, MemoryResult, InMemoryStore


def _dt(dt: float) -> datetime:
    # helper to create deterministic timestamps
    return datetime.fromtimestamp(dt)


@pytest.mark.asyncio
async def test_memory_models_creation():
    m = Memory(
        id="m1",
        content="hello world",
        embedding=None,
        metadata={"source": "unit"},
        timestamp=_dt(1609459200.0),
        source="unit-test",
    )
    assert m.id == "m1"
    assert m.content == "hello world"
    assert m.embedding is None
    assert m.metadata == {"source": "unit"}
    assert isinstance(m.timestamp, datetime)
    assert m.source == "unit-test"


@pytest.mark.asyncio
async def test_inmemory_store_basic_operations():
    store = InMemoryStore()
    t0 = _dt(1609459200.0)
    m1 = Memory(id="m1", content="hello", embedding=[0.1, 0.2], metadata={}, timestamp=t0, source="mem")
    await store.add(m1)
    assert await store.get("m1") is m1

    # delete should return True
    assert await store.delete("m1") is True
    assert await store.get("m1") is None


@pytest.mark.asyncio
async def test_inmemory_store_search_and_clear():
    store = InMemoryStore()
    memories: List[Memory] = [
        Memory(id="m1", content="hello world", embedding=None, metadata={}, timestamp=_dt(1.0), source="s1"),
        Memory(id="m2", content="goodbye world", embedding=None, metadata={}, timestamp=_dt(2.0), source="s1"),
        Memory(id="m3", content="hello memory", embedding=None, metadata={"tag": "test"}, timestamp=_dt(3.0), source="s2"),
    ]
    for m in memories:
        await store.add(m)

    q = MemoryQuery(query="hello", top_k=10, threshold=0.0, filters={})
    results = await store.search(q)
    assert isinstance(results, list)
    assert len(results) >= 1
    # ensure results contain MemoryResult with Memory instances
    for r in results:
        assert isinstance(r.memory, Memory)
        assert isinstance(r.score, float)
        assert isinstance(r.rank, int)

    # test threshold that yields no results
    q2 = MemoryQuery(query="xyz-not-present", top_k=5, threshold=0.9, filters={})
    results2 = await store.search(q2)
    assert results2 == []

    await store.clear()
    assert await store.get("m1") is None

    await store.close()
