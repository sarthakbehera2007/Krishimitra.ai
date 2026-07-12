import builtins

import pytest
import app.db.mongodb as mongodb


@pytest.mark.asyncio
async def test_database_fallback_allows_collection_access():
    await mongodb.connect_to_mongo()
    collection = mongodb.get_collection(mongodb.Collections.FARMERS)

    assert collection is not None


@pytest.mark.asyncio
async def test_database_fallback_creates_simple_store_when_mongomock_unavailable(monkeypatch):
    original_import = builtins.__import__

    def fake_import(name, *args, **kwargs):
        if name == "mongomock_motor":
            raise ImportError("No module named 'mongomock_motor'")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake_import)
    mongodb._db = None
    mongodb._client = None
    mongodb._is_mock = False

    await mongodb.connect_to_mongo()
    collection = mongodb.get_collection(mongodb.Collections.FARMERS)

    assert collection is not None
