"""HTTP API and application factory for IRIS."""

from __future__ import annotations

import re
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi import Path as ApiPath
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, field_validator

from iris.database import Database
from iris.services.analytics import calculate_metrics, moving_average, relative_strength_index
from iris.services.market_data import (
    DemoMarketDataProvider,
    MarketDataService,
    MarketDataUnavailable,
    YahooFinanceProvider,
)
from iris.services.research import build_research_summary
from iris.services.scenarios import run_scenarios
from iris.settings import Settings

SYMBOL_PATTERN = re.compile(r"^[A-Z0-9][A-Z0-9.^=_-]{0,14}$")
ASSET_UNIVERSE = (
    {"symbol": "SPY", "name": "S&P 500 ETF", "category": "ETF"},
    {"symbol": "QQQ", "name": "Nasdaq 100 ETF", "category": "ETF"},
    {"symbol": "AAPL", "name": "Apple Inc.", "category": "Equity"},
    {"symbol": "MSFT", "name": "Microsoft Corporation", "category": "Equity"},
    {"symbol": "NVDA", "name": "NVIDIA Corporation", "category": "Equity"},
    {"symbol": "GOOGL", "name": "Alphabet Inc.", "category": "Equity"},
    {"symbol": "AMZN", "name": "Amazon.com Inc.", "category": "Equity"},
    {"symbol": "TSLA", "name": "Tesla Inc.", "category": "Equity"},
    {"symbol": "BND", "name": "Total Bond Market ETF", "category": "ETF"},
    {"symbol": "GLD", "name": "Gold ETF", "category": "ETF"},
)


class WatchlistCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    symbol: str = Field(min_length=1, max_length=15)

    @field_validator("symbol")
    @classmethod
    def normalize_symbol(cls, value: str) -> str:
        symbol = value.upper()
        if not SYMBOL_PATTERN.fullmatch(symbol):
            raise ValueError("Use a valid ticker symbol (letters, digits, dot, caret, equals, underscore, or hyphen)")
        return symbol


class ScenarioRequest(BaseModel):
    initial_capital: float = Field(default=10000, ge=0, le=100_000_000)
    monthly_contribution: float = Field(default=500, ge=0, le=1_000_000)
    expected_annual_return: float = Field(default=0.07, ge=-0.5, le=0.5)
    years: int = Field(default=10, ge=1, le=50)
    inflation_rate: float = Field(default=0.025, ge=0, le=0.2)


def normalize_symbol(value: str) -> str:
    symbol = value.strip().upper()
    if not SYMBOL_PATTERN.fullmatch(symbol):
        raise HTTPException(status_code=422, detail="Invalid ticker symbol")
    return symbol


def create_app(
    settings: Settings | None = None,
    market_data: MarketDataService | None = None,
    database: Database | None = None,
) -> FastAPI:
    config = settings or Settings.from_env()
    db = database or Database(config.database_path)
    db.initialize()
    if market_data is None:
        provider = DemoMarketDataProvider() if config.data_provider == "demo" else YahooFinanceProvider()
        market_data = MarketDataService(provider, config.cache_ttl_seconds)

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        yield

    app = FastAPI(
        title=config.app_name,
        version="1.0.0",
        description="Investment research, portfolio risk context, and transparent scenario analysis.",
        docs_url=None if config.app_env == "production" else "/docs",
        redoc_url=None,
        openapi_url=None if config.app_env == "production" else "/openapi.json",
        lifespan=lifespan,
    )
    app.state.settings = config
    app.state.database = db
    app.state.market_data = market_data

    @app.middleware("http")
    async def security_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self' data:; style-src 'self'; "
            "script-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'"
        )
        return response

    @app.exception_handler(MarketDataUnavailable)
    async def market_data_error(_: Request, exc: MarketDataUnavailable):
        return JSONResponse(status_code=503, content={"detail": str(exc), "code": "market_data_unavailable"})

    def load_asset(symbol: str, period: str = "1y") -> dict[str, object]:
        prices = market_data.history(symbol, period)
        values = [point.close for point in prices]
        metrics = calculate_metrics(values, config.risk_free_rate)
        provider = market_data.provider
        return {
            "symbol": symbol,
            "name": market_data.display_name(symbol),
            "provider": provider.name,
            "data_mode": provider.data_mode,
            "currency": "Synthetic units" if provider.data_mode == "DEMO" else "Source listing currency (not normalized)",
            "quote": {
                "price": values[-1] if values else None,
                "previous_close": values[-2] if len(values) > 1 else None,
                "change_percent": metrics["daily_change"],
                "as_of": prices[-1].date if prices else None,
            },
            "history": [{"date": point.date, "close": point.close} for point in prices],
            "metrics": metrics,
            "technical": {
                "sma_20": moving_average(values, 20),
                "sma_50": moving_average(values, 50),
                "rsi_14": relative_strength_index(values),
            },
        }

    @app.get("/", include_in_schema=False)
    def home():
        return FileResponse(Path(__file__).parent / "web" / "static" / "index.html")

    @app.get("/api/health", tags=["System"])
    def health():
        try:
            db.list_watchlist()
            database_status = "ok"
        except Exception:
            database_status = "error"
        return {
            "status": "ok" if database_status == "ok" else "degraded",
            "database": database_status,
            "provider": market_data.provider.name,
            "data_mode": market_data.provider.data_mode,
            "environment": config.app_env,
        }

    @app.get("/api/dashboard", tags=["Research"])
    def dashboard():
        watchlist = db.list_watchlist()
        items = []
        for item in watchlist:
            symbol = item["symbol"]
            try:
                asset = load_asset(symbol, "3mo")
                quote = asset["quote"]
                metrics = asset["metrics"]
                items.append({
                    "symbol": symbol, "name": asset["name"], "price": quote["price"],
                    "change_percent": quote["change_percent"], "volatility": metrics["annualized_volatility"],
                    "period_return": metrics["period_return"], "status": "available",
                })
            except MarketDataUnavailable as exc:
                items.append({"symbol": symbol, "name": symbol, "status": "unavailable", "message": str(exc)})
        available = [item for item in items if item["status"] == "available"]
        changes = [item["change_percent"] for item in available if item["change_percent"] is not None]
        volatilities = [item["volatility"] for item in available if item["volatility"] is not None]
        return {
            "data_mode": market_data.provider.data_mode,
            "provider": market_data.provider.name,
            "watchlist_count": len(watchlist),
            "available_count": len(available),
            "average_daily_change": sum(changes) / len(changes) if changes else None,
            "average_annualized_volatility": sum(volatilities) / len(volatilities) if volatilities else None,
            "watchlist": items,
        }

    @app.get("/api/watchlist", tags=["Watchlist"])
    def get_watchlist():
        return {"items": db.list_watchlist()}

    @app.post("/api/watchlist", status_code=201, tags=["Watchlist"])
    def add_watchlist_item(payload: WatchlistCreate):
        if not db.add_symbol(payload.symbol):
            raise HTTPException(status_code=409, detail="Ticker already exists in the watchlist")
        return {"symbol": payload.symbol, "created": True}

    @app.delete("/api/watchlist/{symbol}", tags=["Watchlist"])
    def delete_watchlist_item(symbol: Annotated[str, ApiPath(min_length=1, max_length=15)]):
        normalized = normalize_symbol(symbol)
        if not db.remove_symbol(normalized):
            raise HTTPException(status_code=404, detail="Ticker was not found in the watchlist")
        return {"symbol": normalized, "deleted": True}

    @app.get("/api/assets/search", tags=["Research"])
    def search_assets(q: Annotated[str, Query(min_length=1, max_length=30)]):
        term = q.strip().lower()
        if not term:
            raise HTTPException(status_code=422, detail="Search query cannot be blank")
        return {"results": [asset for asset in ASSET_UNIVERSE if term in asset["symbol"].lower() or term in asset["name"].lower()]}

    @app.get("/api/assets/{symbol}", tags=["Research"])
    def asset_detail(
        symbol: Annotated[str, ApiPath(min_length=1, max_length=15)],
        period: Annotated[str, Query(pattern="^(1mo|3mo|6mo|1y|2y|5y)$")] = "1y",
    ):
        return load_asset(normalize_symbol(symbol), period)

    @app.get("/api/research/{symbol}", tags=["Research"])
    def research(
        symbol: Annotated[str, ApiPath(min_length=1, max_length=15)],
        period: Annotated[str, Query(pattern="^(1mo|3mo|6mo|1y|2y|5y)$")] = "1y",
    ):
        normalized = normalize_symbol(symbol)
        asset = load_asset(normalized, period)
        return {"asset": asset, "research": build_research_summary(normalized, asset["metrics"])}

    @app.post("/api/scenarios", tags=["Risk Lab"])
    def scenarios(payload: ScenarioRequest):
        return run_scenarios(**payload.model_dump())

    static_dir = Path(__file__).parent / "web" / "static"
    app.mount("/static", StaticFiles(directory=static_dir), name="static")
    return app
