from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from sdc.config import Settings
from sdc.main import create_app
from sdc.repository import DataRepository

DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "sample"


@pytest.fixture
def settings() -> Settings:
    return Settings(app_name="Test API", data_dir=DATA_DIR, triage_engine="rules")


@pytest.fixture
def client(settings: Settings) -> TestClient:
    return TestClient(create_app(settings))


@pytest.fixture
def repo() -> DataRepository:
    return DataRepository(DATA_DIR)
