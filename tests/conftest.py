from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app import storage
from app.main import app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    monkeypatch.setattr(storage, "STORAGE_PATH", tmp_path / "products.json")
    monkeypatch.setattr(storage, "TMP_PATH", tmp_path / "products.json.tmp")

    with TestClient(app) as test_client:
        yield test_client
