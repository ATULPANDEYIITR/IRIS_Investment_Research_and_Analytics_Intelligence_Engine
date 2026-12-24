"""Pure financial analytics with explicit handling of incomplete price series."""

from __future__ import annotations

import math
from collections.abc import Sequence

TRADING_DAYS = 252


def _valid_prices(prices: Sequence[float]) -> list[float]:
    values = [float(value) for value in prices]
    if any(not math.isfinite(value) or value <= 0 for value in values):
        raise ValueError("Prices must be finite positive numbers")
    return values


def daily_returns(prices: Sequence[float]) -> list[float]:
    values = _valid_prices(prices)
    return [current / previous - 1 for previous, current in zip(values, values[1:], strict=False)]


def annualized_volatility(prices: Sequence[float]) -> float | None:
    returns = daily_returns(prices)
    if len(returns) < 2:
        return None
    mean = sum(returns) / len(returns)
    variance = sum((value - mean) ** 2 for value in returns) / (len(returns) - 1)
    return math.sqrt(variance * TRADING_DAYS)


def compound_annual_growth_rate(prices: Sequence[float]) -> float | None:
    values = _valid_prices(prices)
    if len(values) < 2:
        return None
    years = (len(values) - 1) / TRADING_DAYS
    return (values[-1] / values[0]) ** (1 / years) - 1 if years > 0 else None


def maximum_drawdown(prices: Sequence[float]) -> float | None:
    values = _valid_prices(prices)
    if len(values) < 2:
        return None
    peak = values[0]
    worst = 0.0
    for value in values:
        peak = max(peak, value)
        worst = min(worst, value / peak - 1)
    return worst


def sharpe_ratio(prices: Sequence[float], risk_free_rate: float = 0.04) -> float | None:
    returns = daily_returns(prices)
    if len(returns) < 2:
        return None
    mean = sum(returns) / len(returns)
    variance = sum((value - mean) ** 2 for value in returns) / (len(returns) - 1)
    daily_volatility = math.sqrt(variance)
    if daily_volatility == 0:
        return None
    return (mean * TRADING_DAYS - risk_free_rate) / (daily_volatility * math.sqrt(TRADING_DAYS))


def relative_strength_index(prices: Sequence[float], period: int = 14) -> float | None:
    values = _valid_prices(prices)
    if period < 2:
        raise ValueError("RSI period must be at least 2")
    changes = [right - left for left, right in zip(values, values[1:], strict=False)]
    if len(changes) < period:
        return None
    initial = changes[:period]
    average_gain = sum(max(change, 0.0) for change in initial) / period
    average_loss = sum(max(-change, 0.0) for change in initial) / period
    for change in changes[period:]:
        average_gain = (average_gain * (period - 1) + max(change, 0.0)) / period
        average_loss = (average_loss * (period - 1) + max(-change, 0.0)) / period
    if average_loss == 0:
        return 100.0 if average_gain > 0 else 50.0
    strength = average_gain / average_loss
    return 100 - 100 / (1 + strength)


def moving_average(prices: Sequence[float], period: int) -> float | None:
    values = _valid_prices(prices)
    if period < 1:
        raise ValueError("Moving-average period must be positive")
    return sum(values[-period:]) / period if len(values) >= period else None


def calculate_metrics(
    prices: Sequence[float], risk_free_rate: float = 0.04
) -> dict[str, float | int | None]:
    values = _valid_prices(prices)
    returns = daily_returns(values)
    return {
        "latest_price": values[-1] if values else None,
        "period_return": values[-1] / values[0] - 1 if len(values) >= 2 else None,
        "daily_change": values[-1] / values[-2] - 1 if len(values) >= 2 else None,
        "cagr": compound_annual_growth_rate(values),
        "annualized_volatility": annualized_volatility(values),
        "max_drawdown": maximum_drawdown(values),
        "sharpe_ratio": sharpe_ratio(values, risk_free_rate),
        "rsi_14": relative_strength_index(values),
        "sma_20": moving_average(values, 20),
        "sma_50": moving_average(values, 50),
        "observations": len(values),
        "return_observations": len(returns),
    }
