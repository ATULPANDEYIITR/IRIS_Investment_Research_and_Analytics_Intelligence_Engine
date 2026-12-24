"""Transparent deterministic contribution scenarios (not probabilistic forecasts)."""

from __future__ import annotations


def future_value(initial_capital: float, monthly_contribution: float, annual_return: float, years: int) -> float:
    monthly_rate = (1 + annual_return) ** (1 / 12) - 1
    balance = initial_capital
    for _ in range(years * 12):
        balance = balance * (1 + monthly_rate) + monthly_contribution
    return balance


def run_scenarios(
    initial_capital: float,
    monthly_contribution: float,
    expected_annual_return: float,
    years: int,
    inflation_rate: float = 0.025,
) -> dict[str, object]:
    if initial_capital < 0 or monthly_contribution < 0:
        raise ValueError("Capital and contributions cannot be negative")
    if not -0.5 <= expected_annual_return <= 0.5:
        raise ValueError("Expected annual return must be between -50% and 50%")
    if not 1 <= years <= 50:
        raise ValueError("Years must be between 1 and 50")
    if not 0 <= inflation_rate <= 0.2:
        raise ValueError("Inflation must be between 0% and 20%")
    assumptions = {
        "bear": max(-0.6, expected_annual_return - 0.10),
        "base": expected_annual_return,
        "bull": min(0.6, expected_annual_return + 0.10),
    }
    contributions = initial_capital + monthly_contribution * years * 12
    scenarios = {}
    for label, annual_return in assumptions.items():
        nominal = future_value(initial_capital, monthly_contribution, annual_return, years)
        real = nominal / ((1 + inflation_rate) ** years)
        scenarios[label] = {
            "annual_return_assumption": annual_return,
            "nominal_value": round(nominal, 2),
            "inflation_adjusted_value": round(real, 2),
            "gain_or_loss_vs_contributions": round(nominal - contributions, 2),
        }
    return {
        "years": years,
        "total_contributions": round(contributions, 2),
        "inflation_assumption": inflation_rate,
        "method": "Monthly compounding with end-of-month contributions; deterministic return assumptions.",
        "scenarios": scenarios,
        "disclaimer": "Illustrative sensitivity analysis only. Outcomes are not guaranteed or probabilistic forecasts.",
    }
