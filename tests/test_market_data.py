import pytest

from iris.services.market_data import DemoMarketDataProvider, MarketDataService, PricePoint


def test_demo_provider_is_deterministic_and_labeled() -> None:
    provider = DemoMarketDataProvider()
    first = provider.history("SPY", "1mo")
    assert first == provider.history("SPY", "1mo")
    assert len(first) == 22
    assert provider.data_mode == "DEMO"
    assert first[-1].close > 0


def test_demo_provider_rejects_unknown_period() -> None:
    with pytest.raises(ValueError):
        DemoMarketDataProvider().history("SPY", "10y")


class CountingProvider:
    name = "counting"
    data_mode = "TEST"

    def __init__(self) -> None:
        self.calls = 0

    def history(self, symbol: str, period: str = "1y") -> list[PricePoint]:
        self.calls += 1
        return [PricePoint("2026-01-01", float(self.calls))]


def test_market_data_service_caches_and_bounds_entries() -> None:
    provider = CountingProvider()
    service = MarketDataService(provider, ttl_seconds=3600, max_entries=2)
    assert service.history("AAA") == service.history("AAA")
    assert provider.calls == 1
    service.history("BBB")
    service.history("CCC")
    assert len(service._cache) <= 2
    assert provider.calls == 3


def test_market_data_cache_rejects_invalid_limits() -> None:
    with pytest.raises(ValueError):
        MarketDataService(CountingProvider(), ttl_seconds=-1)
    with pytest.raises(ValueError):
        MarketDataService(CountingProvider(), max_entries=0)
