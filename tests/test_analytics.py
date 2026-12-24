import math

import pytest

from iris.services.analytics import (
    annualized_volatility,
    calculate_metrics,
    compound_annual_growth_rate,
    daily_returns,
    maximum_drawdown,
    moving_average,
    relative_strength_index,
    sharpe_ratio,
)


def test_daily_returns_are_fractional_and_ordered() -> None:
    assert daily_returns([100, 110, 99]) == pytest.approx([0.1, -0.1])


def test_drawdown_tracks_peak_to_trough_decline() -> None:
    assert maximum_drawdown([100, 120, 90, 110]) == pytest.approx(-0.25)


def test_moving_average_requires_full_window() -> None:
    assert moving_average([10, 20, 30], 2) == pytest.approx(25)
    assert moving_average([10], 2) is None


def test_rsi_bounds_and_flat_series() -> None:
    assert relative_strength_index([float(value) for value in range(1, 20)]) == 100
    assert relative_strength_index([10] * 20) == 50
    assert relative_strength_index([10, 11, 10, 11, 10, 11, 10, 11, 10, 11, 10, 11, 10, 11, 10]) is not None


def test_growth_and_volatility_are_defined_for_sufficient_history() -> None:
    prices = [100 + index for index in range(30)]
    assert compound_annual_growth_rate(prices) > 0
    assert annualized_volatility(prices) >= 0
    assert sharpe_ratio(prices) is not None


def test_sharpe_is_none_for_zero_volatility() -> None:
    assert sharpe_ratio([100, 100, 100, 100]) is None


def test_calculate_metrics_handles_empty_history() -> None:
    metrics = calculate_metrics([])
    assert metrics["latest_price"] is None
    assert metrics["period_return"] is None
    assert metrics["annualized_volatility"] is None
    assert metrics["observations"] == 0


def test_calculate_metrics_handles_short_history() -> None:
    metrics = calculate_metrics([100])
    assert metrics["latest_price"] == 100
    assert metrics["period_return"] is None
    assert metrics["sma_20"] is None
    assert metrics["rsi_14"] is None


@pytest.mark.parametrize("prices", [[0, 1], [-1, 2], [1, math.inf], [1, math.nan]])
def test_invalid_prices_are_rejected(prices: list[float]) -> None:
    with pytest.raises(ValueError):
        daily_returns(prices)


def test_invalid_periods_are_rejected() -> None:
    with pytest.raises(ValueError):
        moving_average([10, 11], 0)
    with pytest.raises(ValueError):
        relative_strength_index([10, 11, 12], 1)
