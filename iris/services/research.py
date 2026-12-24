"""Rule-based, explainable observations. This module does not issue trade calls."""

from __future__ import annotations


def build_research_summary(symbol: str, metrics: dict[str, float | int | None]) -> dict[str, object]:
    observations: list[dict[str, str]] = []
    volatility = metrics.get("annualized_volatility")
    drawdown = metrics.get("max_drawdown")
    sharpe = metrics.get("sharpe_ratio")
    rsi = metrics.get("rsi_14")
    cagr = metrics.get("cagr")

    if volatility is not None:
        if volatility >= 0.35:
            observations.append({"level": "attention", "title": "Elevated realized volatility", "detail": "The observed annualized price variability is high relative to a low-volatility reference. Review horizon and risk capacity."})
        elif volatility <= 0.12:
            observations.append({"level": "positive", "title": "Lower observed volatility", "detail": "Recent realized variability is comparatively contained. This does not remove market or gap risk."})
        else:
            observations.append({"level": "neutral", "title": "Moderate realized volatility", "detail": "Observed price variability is between the lower- and higher-volatility reference bands."})
    if drawdown is not None:
        observations.append({"level": "attention" if drawdown <= -0.2 else "neutral", "title": "Peak-to-trough drawdown", "detail": f"The largest observed decline from a prior peak in this sample was {abs(drawdown):.1%}."})
    if sharpe is not None:
        observations.append({"level": "positive" if sharpe > 1 else "attention" if sharpe < 0 else "neutral", "title": "Risk-adjusted return context", "detail": f"The sample Sharpe ratio is {sharpe:.2f}, using the configured annual risk-free-rate assumption. Historical ratios are not forecasts."})
    if rsi is not None:
        label = "upper range" if rsi >= 70 else "lower range" if rsi <= 30 else "middle range"
        observations.append({"level": "attention" if rsi >= 70 or rsi <= 30 else "neutral", "title": "14-period RSI", "detail": f"RSI is {rsi:.1f}, currently in the {label}. RSI is a descriptive momentum measure, not a standalone signal."})
    if cagr is not None:
        observations.append({"level": "neutral", "title": "Historical annualized growth", "detail": f"The annualized growth rate over the available sample is {cagr:.1%}. It should not be extrapolated as an expected return."})
    return {
        "symbol": symbol,
        "classification": "Descriptive research, not investment advice",
        "observations": observations,
        "limitations": [
            "Historical prices and indicators do not predict future performance.",
            "This summary does not account for taxes, fees, liquidity, or an investor's circumstances.",
            "Confirm source quality, corporate actions, and instrument details before relying on analysis.",
        ],
    }
