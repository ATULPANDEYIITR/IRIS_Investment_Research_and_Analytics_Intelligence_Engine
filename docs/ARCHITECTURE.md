# Architecture and Engineering Notes

## Design goals

IRIS separates data access, quantitative calculation, descriptive research, HTTP delivery, and presentation. The initial release favors a small operational footprint: one Python service and one local SQLite database.

## Components

- **Presentation:** static HTML, CSS, and vanilla JavaScript in iris/web/static. The UI calls the same-origin JSON API and escapes data before rendering provider values into HTML.
- **API:** iris/api.py owns FastAPI routes, Pydantic validation, security headers, and provider-error translation. The create_app factory accepts settings, provider service, and database dependencies so tests can isolate state.
- **Persistence:** iris/database.py stores normalized ticker symbols in SQLite. Statements are parameterized, schema creation is idempotent, and operations use short-lived connections.
- **Market data:** MarketDataService depends on a provider protocol. DemoMarketDataProvider emits deterministic synthetic series. YahooFinanceProvider is an explicit adapter. The cache is process-local and bounded by TTL and entry count, not a distributed cache.
- **Analytics:** iris/services/analytics.py contains pure functions. Positive finite prices are required; insufficient history yields null metrics where calculation is not meaningful.
- **Research:** iris/services/research.py converts selected metrics into explainable observations. It does not generate allocations, security ratings, or trading signals.
- **Scenarios:** iris/services/scenarios.py compounds monthly contributions under bear/base/bull return assumptions and discounts nominal outcomes by an inflation assumption.

## API and state flow

The dashboard endpoint reads the local watchlist, requests bounded three-month series per symbol, and aggregates available observations. Asset detail and research endpoints request one instrument at a time. Provider errors are surfaced as HTTP 503 responses; a provider failure does not trigger an automatic demo fallback.

## Reliability and safety boundaries

- No external provider is required in demo mode.
- No market price is described as live unless the Yahoo provider is explicitly selected; even then, data is historical and source availability is upstream-controlled.
- Watchlist writes are local, parameterized, and idempotent at the database layer.
- API inputs are bounded through Pydantic and route validation.
- Responses include baseline browser security headers and the interface has no third-party script dependency.
- Docker runs as a non-root account and Compose uses a local host binding by default.
- There is no authentication or tenant isolation. Treat the service as private until an access-control layer is added.

## Known technical limits

- The market-data cache is per process and is cleared on restart.
- SQLite is suited to a personal or low-concurrency instance, not a multi-writer shared deployment.
- The Yahoo adapter depends on the upstream yfinance package and Yahoo response behaviour.
- Price history uses adjusted daily closes, but currency is not normalized across exchanges.
- Metrics are historical summaries and do not establish expected returns or investment suitability.
- Rule-based observations are transparent thresholds, not statistical inference or predictive signals.
