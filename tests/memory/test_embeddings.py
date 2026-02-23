
import sys
import types
from openclaw.memory.embeddings import EmbeddingCache, OpenAIEmbeddingProvider, SentenceTransformerProvider


def test_embedding_cache_lru_eviction():
    cache = EmbeddingCache(max_size=2)
    cache.put("a", [1.0, 1.0])
    cache.put("b", [2.0, 2.0])
    assert cache.get("a") == [1.0, 1.0]
    # Accessing 'a' makes it recently used; evict will occur on next insert
    cache.get("a")
    cache.put("c", [3.0, 3.0])
    # 'b' should be evicted, 'a' and 'c' retained
    assert cache.get("a") == [1.0, 1.0]
    assert cache.get("c") == [3.0, 3.0]
    assert cache.get("b") is None


def test_openai_embedding_provider_caching_and_batch(monkeypatch):
    provider = OpenAIEmbeddingProvider(model="text-embedding-3-small", max_retries=1, cache=EmbeddingCache(max_size=10))

    # Fake back-end call: return deterministic vectors
    def fake_call(texts):
        return [[0.1] * provider.dimensions() for _ in texts]

    provider._call_openai = fake_call  # type: ignore

    vecs = provider.embed_batch(["hello", "world"])
    assert isinstance(vecs, list) and len(vecs) == 2
    assert vecs[0] == [0.1] * provider.dimensions()

    # Ensure second call uses cache for at least one item and does not call API again
    called = {"count": 0}
    def again(texts):
        called["count"] += 1
        return fake_call(texts)
    provider._call_openai = again  # type: ignore
    vecs2 = provider.embed_batch(["hello"])  # this should be served from cache
    assert vecs2 == [[0.1] * provider.dimensions()]
    assert called["count"] == 0


def test_sentence_transformer_provider_lazy_loading(monkeypatch):
    # Create a fake sentence_transformers module with a simple SentenceTransformer
    mod_name = "sentence_transformers"
    fake_module = types.ModuleType(mod_name)
    class FakeST:
        def __init__(self, name: str):
            self.name = name
        def encode(self, texts):
            # Return a vector of fixed length 3 for simplicity
            return [[0.1, 0.2, 0.3] for _ in texts]
        def get_sentence_embedding_dimension(self):
            return 3
    fake_module.SentenceTransformer = FakeST
    sys.modules[mod_name] = fake_module

    provider = SentenceTransformerProvider(model_name="fake-model")
    # First call should trigger lazy loading
    embeddings = provider.embed_batch(["alpha", "beta"])
    assert embeddings == [[0.1, 0.2, 0.3], [0.1, 0.2, 0.3]]
    # Ensure model was loaded lazily
    assert provider._model is not None

    # Cleanup the fake module from sys.modules
    del sys.modules[mod_name]
