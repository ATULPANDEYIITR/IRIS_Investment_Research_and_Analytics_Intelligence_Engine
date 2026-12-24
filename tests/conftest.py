from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from iris.api import create_app
from iris.database import Database
from iris.services.market_data import DemoMarketDataProvider, MarketDataService
from iris.settings import Settings


@pytest.fixture()
def client(tmp_path: Path):
    settings = Settings(database_path=tmp_path / "test.db", app_env="test", data_provider="demo")
    app = create_app(
        settings=settings,
        market_data=MarketDataService(DemoMarketDataProvider(), ttl_seconds=0),
        database=Database(settings.database_path),
    )
    with TestClient(app) as test_client:
        yield test_client
