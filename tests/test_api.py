from fastapi.testclient import TestClient


def test_home_page_and_security_headers(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert "IRIS" in response.text
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert "default-src 'self'" in response.headers["content-security-policy"]


def test_health_reports_demo_mode(client: TestClient) -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["data_mode"] == "DEMO"


def test_dashboard_returns_watchlist_and_summary(client: TestClient) -> None:
    body = client.get("/api/dashboard").json()
    assert body["watchlist_count"] == 5
    assert body["available_count"] == 5
    assert body["data_mode"] == "DEMO"
    assert {item["symbol"] for item in body["watchlist"]} >= {"SPY", "QQQ"}


def test_asset_history_and_metrics(client: TestClient) -> None:
    body = client.get("/api/assets/SPY?period=6mo").json()
    assert body["symbol"] == "SPY"
    assert body["data_mode"] == "DEMO"
    assert len(body["history"]) == 126
    assert body["metrics"]["observations"] == 126


def test_invalid_period_and_symbol_are_rejected(client: TestClient) -> None:
    assert client.get("/api/assets/SPY?period=decade").status_code == 422
    assert client.get("/api/assets/INVALID%20TICKER").status_code == 422


def test_watchlist_create_duplicate_and_delete(client: TestClient) -> None:
    created = client.post("/api/watchlist", json={"symbol": "googl"})
    assert created.status_code == 201
    assert created.json()["symbol"] == "GOOGL"
    assert client.post("/api/watchlist", json={"symbol": "GOOGL"}).status_code == 409
    assert client.delete("/api/watchlist/GOOGL").status_code == 200
    assert client.delete("/api/watchlist/GOOGL").status_code == 404


def test_watchlist_rejects_invalid_symbols(client: TestClient) -> None:
    assert client.post("/api/watchlist", json={"symbol": "bad ticker!"}).status_code == 422


def test_asset_search_is_bounded_and_case_insensitive(client: TestClient) -> None:
    response = client.get("/api/assets/search?q=apple")
    assert response.status_code == 200
    assert response.json()["results"][0]["symbol"] == "AAPL"
    assert client.get("/api/assets/search?q=").status_code == 422
    assert client.get("/api/assets/search?q=%20%20").status_code == 422


def test_research_endpoint_explains_limitations(client: TestClient) -> None:
    body = client.get("/api/research/MSFT").json()
    assert body["research"]["classification"] == "Descriptive research, not investment advice"
    assert len(body["research"]["limitations"]) >= 2
    short_history = client.get("/api/research/MSFT?period=1mo").json()
    assert len(short_history["asset"]["history"]) == 22
    assert short_history["asset"]["metrics"]["observations"] == 22
    assert client.get("/api/research/MSFT?period=unknown").status_code == 422


def test_scenario_endpoint_validates_inputs_and_returns_cases(client: TestClient) -> None:
    response = client.post("/api/scenarios", json={"initial_capital": 10000, "monthly_contribution": 250, "years": 5})
    assert response.status_code == 200
    cases = response.json()["scenarios"]
    assert set(cases) == {"bear", "base", "bull"}
    assert cases["bull"]["nominal_value"] > cases["bear"]["nominal_value"]
    assert client.post("/api/scenarios", json={"years": 0}).status_code == 422


def test_production_hides_interactive_api_documentation(tmp_path) -> None:
    from fastapi.testclient import TestClient

    from iris.api import create_app
    from iris.settings import Settings

    app = create_app(Settings(database_path=tmp_path / "production.db", app_env="production"))
    with TestClient(app) as production_client:
        assert production_client.get("/docs").status_code == 404
        assert production_client.get("/openapi.json").status_code == 404
        assert production_client.get("/api/health").json()["environment"] == "production"
