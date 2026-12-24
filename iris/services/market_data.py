"""Market-data adapters. Demo prices are synthetic; Yahoo data is opt-in."""

from __future__ import annotations

import hashlib
import random
import threading
import time
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Protocol


class MarketDataUnavailable(RuntimeError):
    """Raised when a configured market-data source cannot return prices."""


@dataclass(frozen=True, slots=True)
class PricePoint:
    date: str
    close: float


class MarketDataProvider(Protocol):
    name: str
    data_mode: str

    def history(self, symbol: str, period: str = "1y") -> list[PricePoint]: ...


class DemoMarketDataProvider:
    """Deterministic synthetic data for exploration; never represents real quotes."""

    name = "IRIS Synthetic Market Simulator"
    data_mode = "DEMO"
    _NAMES = {
        "SPY": "S&P 500 ETF (demo series)", "QQQ": "Nasdaq 100 ETF (demo series)",
        "AAPL": "Apple Inc. (demo series)", "MSFT": "Microsoft Corporation (demo series)",
        "NVDA": "NVIDIA Corporation (demo series)", "GOOGL": "Alphabet Inc. (demo series)",
        "AMZN": "Amazon.com Inc. (demo series)", "TSLA": "Tesla Inc. (demo series)",
        "BND": "Total Bond Market ETF (demo series)", "GLD": "Gold ETF (demo series)",
    }

    def history(self, symbol: str, period: str = "1y") -> list[PricePoint]:
        count = {"1mo": 22, "3mo": 63, "6mo": 126, "1y": 252, "2y": 504, "5y": 1260}.get(period)
        if count is None:
            raise ValueError("Period must be one of 1mo, 3mo, 6mo, 1y, 2y, or 5y")
        seed = int.from_bytes(hashlib.sha256(symbol.encode("utf-8")).digest()[:8], "big")
        generator = random.Random(seed)
        value = 40 + (seed % 42_000) / 100
        drift = ((seed % 17) - 5) / 100_000
        volatility = 0.007 + (seed % 8) / 1_000
        prices = []
        for _ in range(count):
            daily_return = max(-0.12, min(0.12, generator.gauss(drift, volatility)))
            value = max(1.0, value * (1 + daily_return))
            prices.append(value)
        dates = []
        cursor = date.today()
        while len(dates) < count:
            if cursor.weekday() < 5:
                dates.append(cursor)
            cursor -= timedelta(days=1)
        dates.reverse()
        return [PricePoint(day.isoformat(), round(price, 2)) for day, price in zip(dates, prices, strict=True)]

    def display_name(self, symbol: str) -> str:
        return self._NAMES.get(symbol, f"{symbol} (demo series)")


class YahooFinanceProvider:
    """Optional Yahoo Finance adapter; subject to upstream availability and terms."""

    name = "Yahoo Finance via yfinance"
    data_mode = "UPSTREAM_HISTORY"

    def history(self, symbol: str, period: str = "1y") -> list[PricePoint]:
        try:
            import yfinance as yf  # type: ignore[import-not-found]
            frame = yf.download(
                symbol, period=period, interval="1d", auto_adjust=True,
                progress=False, threads=False, timeout=10,
            )
            if frame.empty or "Close" not in frame.columns:
                raise MarketDataUnavailable(f"No market history returned for {symbol}")
            close = frame["Close"]
            if hasattr(close, "columns"):
                close = close.iloc[:, 0]
            points = [
                PricePoint(index.date().isoformat(), round(float(value), 4))
                for index, value in close.dropna().items()
            ]
            if not points:
                raise MarketDataUnavailable(f"No valid closing prices returned for {symbol}")
            return points
        except MarketDataUnavailable:
            raise
        except ImportError as exc:
            raise MarketDataUnavailable(
                "Yahoo provider is selected but yfinance is not installed. Install project requirements."
            ) from exc
        except Exception as exc:
            raise MarketDataUnavailable(f"Yahoo Finance could not provide {symbol}: {exc}") from exc

    def display_name(self, symbol: str) -> str:
        return symbol


class MarketDataService:
    def __init__(self, provider: MarketDataProvider, ttl_seconds: int = 300, max_entries: int = 128) -> None:
        if ttl_seconds < 0 or max_entries < 1:
            raise ValueError("Cache TTL must be non-negative and max_entries must be positive")
        self.provider = provider
        self.ttl_seconds = ttl_seconds
        self.max_entries = max_entries
        self._cache: dict[tuple[str, str], tuple[float, list[PricePoint]]] = {}
        self._lock = threading.Lock()

    def history(self, symbol: str, period: str = "1y") -> list[PricePoint]:
        key = (symbol, period)
        now = time.monotonic()
        with self._lock:
            cached = self._cache.get(key)
            if cached and now - cached[0] < self.ttl_seconds:
                return list(cached[1])
        points = self.provider.history(symbol, period)
        with self._lock:
            expired = [item for item, (created, _) in self._cache.items() if now - created >= self.ttl_seconds]
            for item in expired:
                self._cache.pop(item, None)
            self._cache.pop(key, None)
            while len(self._cache) >= self.max_entries:
                self._cache.pop(next(iter(self._cache)))
            self._cache[key] = (now, list(points))
        return points

    def display_name(self, symbol: str) -> str:
        method = getattr(self.provider, "display_name", None)
        return method(symbol) if callable(method) else symbol
