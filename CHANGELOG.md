# Changelog

Notable changes to IRIS are recorded here.

## Unreleased

### Added
- Responsive investment research dashboard with explicit synthetic-data labeling.
- Demo and opt-in Yahoo Finance historical-data adapters with bounded in-memory caching.
- SQLite-backed watchlist management and validated REST endpoints.
- Return, CAGR, annualized volatility, maximum drawdown, Sharpe, RSI, and moving-average analytics.
- Explainable, rule-based research observations with explicit interpretation limits.
- Deterministic bear/base/bull contribution scenarios with inflation-adjusted values.
- API security headers, health endpoint, Docker packaging, and non-root container execution.
- Python 3.11–3.13 CI workflow, tests, configuration template, Dependabot, and operator documentation.

### Notes
- The default provider is synthetic demo data. It is not a substitute for market quotations.
- The application does not execute trades or connect to brokerages.
