"""Shared pytest fixtures for the RepoLens test suite."""
import pytest
from fastapi.testclient import TestClient

import src.database as db_module
from src.main import app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    """API test client backed by a temporary SQLite database (never the real repolens.db)."""
    test_db = str(tmp_path / "test_repolens.db")
    monkeypatch.setattr(db_module, "DB_PATH", test_db)
    db_module.init_db(test_db)
    with TestClient(app) as test_client:
        yield test_client
