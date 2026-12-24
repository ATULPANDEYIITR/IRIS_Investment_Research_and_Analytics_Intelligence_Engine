# IRIS — Investment Research and Analytics Intelligence Engine

IRIS is a self-hostable investment research workspace for exploring market history, monitoring a research watchlist, reviewing quantitative risk metrics, and stress-testing long-term contribution assumptions. It is designed for research and education. It does not execute trades, connect to brokerage accounts, or provide personalized investment recommendations.

## Product capabilities

- **Research dashboard:** market-series coverage, average daily movement, realized volatility, and a historical price chart.
- **Asset research desk:** selectable historical windows, close-price history, period return, annualized volatility, maximum drawdown, CAGR, Sharpe ratio, moving averages, and RSI.
- **Explainable observations:** rule-based descriptions that show why a metric may deserve attention. They are descriptive, not buy/sell signals.
- **Persistent watchlist:** add, remove, and retain ticker symbols in a local SQLite database.
- **Risk lab:** deterministic bear/base/bull contribution scenarios with explicit return and inflation assumptions.
- **Responsive interface:** keyboard-accessible controls, mobile layouts, visible data-mode labeling, reduced-motion support, and no third-party front-end dependencies.
- **Operational safeguards:** validated inputs, parameterized SQL, security response headers, health endpoint, container health check, and CI workflow.

## Data integrity and important limitations

The default demo provider generates deterministic **synthetic** price series. It is clearly labeled in the interface and API and must never be interpreted as a real quote or historical market record. Synthetic data is for exploring the product and its calculations only.

To request upstream historical market data, set IRIS_DATA_PROVIDER=yahoo. IRIS then uses the optional yfinance adapter to retrieve Yahoo Finance history. Install the dependency with python -m pip install yfinance or install the project with its yahoo extra. Yahoo Finance availability, accuracy, rate limits, symbol coverage, and terms are controlled by the upstream provider. The adapter does not silently substitute synthetic prices when a Yahoo request fails. Data is not normalized across listing currencies; check the instrument exchange and currency before comparing price levels.

IRIS uses adjusted daily closing prices from the provider. Historical returns, volatility, drawdown, RSI, Sharpe ratios, and deterministic scenarios are not forecasts. The scenario model excludes tax, fees, liquidity, changing contribution amounts, volatility paths, and sequence-of-returns risk. Nothing in this application is a recommendation to buy, sell, or hold a security. Consult qualified professionals for decisions requiring personal financial, tax, or legal context.

## Requirements

- Python 3.11 or later. CI is configured for Python 3.11, 3.12, and 3.13.
- pip.
- Optional: Docker Engine and Docker Compose.
- Optional: outbound internet access and Yahoo Finance availability when using the Yahoo provider.

## Quick start

### 1. Create an isolated environment

    python -m venv .venv

Activate it:

- Windows PowerShell: .venv\Scripts\Activate.ps1
- macOS / Linux: source .venv/bin/activate

### 2. Install dependencies

    python -m pip install --upgrade pip
    python -m pip install -r requirements.txt

For development, tests, linting, and dependency auditing:

    python -m pip install -r requirements-dev.txt

To install the project as a package with Yahoo Finance support and development tools:

    python -m pip install -e ".[yahoo,dev]"

### 3. Configure the application

Copy .env.example to .env and adjust the values as needed. The application reads environment variables directly; .env is a reference template and is not automatically loaded by the Python process. Set environment variables in your shell, process manager, or container runtime. Docker Compose reads .env for variable interpolation.

The default provider is demo, which requires no market-data credentials and makes no external data requests. The Yahoo adapter is an upstream historical-data source, not a streaming quote feed.

### 4. Start IRIS

    uvicorn main:app --host 127.0.0.1 --port 8000

Open http://127.0.0.1:8000. API documentation is available at /docs in development and test environments. It is disabled in production mode.

An alternative launcher is python main.py.

## Configuration

| Variable | Default | Description |
|---|---|---|
| IRIS_ENV | development | development, test, or production. Production disables interactive API docs. |
| IRIS_APP_NAME | IRIS \| Investment Research Intelligence | API title. |
| IRIS_DATA_PROVIDER | demo | demo for synthetic data or yahoo for Yahoo Finance history. |
| IRIS_DATABASE_PATH | data/iris.db | SQLite database path. Parent directories are created automatically. |
| IRIS_CACHE_TTL_SECONDS | 300 | In-memory market-history cache duration, from 0 to 86,400 seconds. |
| IRIS_RISK_FREE_RATE | 0.04 | Annual risk-free-rate assumption for Sharpe calculations, from -5% to 25%. |

Example PowerShell configuration for the Yahoo provider:

    $env:IRIS_DATA_PROVIDER = "yahoo"
    $env:IRIS_ENV = "development"
    uvicorn main:app --host 127.0.0.1 --port 8000

Example macOS / Linux configuration:

    export IRIS_DATA_PROVIDER=yahoo
    export IRIS_ENV=development
    uvicorn main:app --host 127.0.0.1 --port 8000

Yahoo Finance may change availability or response formats. IRIS returns a 503 with an explicit provider error rather than fabricating a live result.

## Usage

1. Start in demo mode and confirm the DEMO DATA indicator is visible.
2. Select an asset from the chart controls or search by ticker/name.
3. Use Market Research to choose a history window and review metrics and observations.
4. Add or remove tickers in Watchlist. The watchlist is stored in SQLite on the server where IRIS runs.
5. Use Risk Lab to change capital, monthly contributions, return assumptions, inflation, and horizon. Compare the deterministic cases and their inflation-adjusted values.
6. Select the Yahoo provider only when you need upstream market history and have reviewed its limitations.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/health | Application, database, provider, and data-mode status. |
| GET | /api/dashboard | Watchlist coverage and aggregated research metrics. |
| GET | /api/watchlist | List tracked tickers. |
| POST | /api/watchlist | Add a ticker, for example a JSON body with symbol GOOGL. |
| DELETE | /api/watchlist/{symbol} | Remove a tracked ticker. |
| GET | /api/assets/search?q=apple | Search the built-in asset directory. |
| GET | /api/assets/{symbol}?period=1y | Price history and quantitative metrics. Periods: 1mo, 3mo, 6mo, 1y, 2y, 5y. |
| GET | /api/research/{symbol}?period=1y | Asset metrics plus rule-based observations for the selected history window. |
| POST | /api/scenarios | Run a validated deterministic contribution scenario. |

Scenario request example:

    {
      "initial_capital": 10000,
      "monthly_contribution": 500,
      "expected_annual_return": 0.07,
      "years": 10,
      "inflation_rate": 0.025
    }

The API validates numeric ranges and returns bear/base/bull outputs with the assumptions used. It does not return a probability of achieving any value.

## Architecture

    Browser (HTML / CSS / vanilla JavaScript)
                      |
                      v
                FastAPI application
                 /      |       \
                v       v        v
           Watchlist  Analytics  Scenario engine
                |       ^
                v       |
              SQLite  MarketDataService
                          |
                   +------+------+
                   |             |
              Demo provider  Yahoo adapter

- main.py: ASGI entry point and local launcher.
- iris/api.py: application factory, request validation, routes, and security headers.
- iris/settings.py: environment configuration and validation.
- iris/database.py: SQLite watchlist persistence.
- iris/services/analytics.py: pure financial-statistics functions.
- iris/services/market_data.py: provider interface, synthetic generator, Yahoo adapter, and cache.
- iris/services/research.py: auditable rule-based descriptions.
- iris/services/scenarios.py: deterministic monthly compounding model.
- iris/web/static/: responsive single-page interface.
- tests/: API, persistence, and analytics tests.

See docs/ARCHITECTURE.md for design notes and docs/DEPLOYMENT.md for container guidance.

## Testing and code quality

    python -m compileall -q iris main.py tests
    python -m pytest -q
    ruff check .
    pip-audit -r requirements-dev.txt

CI is configured for lint and tests on Python 3.11, 3.12, and 3.13 for pushes and pull requests targeting main, plus a dependency audit and container build.

## Deployment

A Dockerfile and Docker Compose configuration are included. The Compose service binds to 127.0.0.1 on the host by default, persists SQLite in a named volume, runs as a non-root user, and has a health check. See docs/DEPLOYMENT.md.

The application has no built-in user authentication or multi-tenant isolation. Keep it on localhost or place it behind a trusted authentication gateway/VPN before allowing network access. Do not expose the watchlist API directly to an untrusted public network. No hosting platform, production database, or paid service is provisioned by this repository.

## Troubleshooting

- **ModuleNotFoundError: iris:** run commands from the repository root and activate the virtual environment.
- **Port 8000 is busy:** use port 8001 and browse to the matching local URL.
- **Database permission error:** ensure the process can write to the parent directory of IRIS_DATABASE_PATH.
- **Yahoo provider returns 503:** verify outbound connectivity, ticker spelling, Yahoo service availability, and dependency installation. Switch to demo to explore the interface without upstream data.
- **Stale prices:** reduce IRIS_CACHE_TTL_SECONDS or restart the process to clear the in-memory cache.
- **API docs are not visible:** /docs is intentionally disabled when IRIS_ENV=production.
- **A ticker is not in search:** the built-in search covers a small starter universe; valid symbols can still be added to the watchlist and queried through the selected data provider.

## Security and support

See SECURITY.md for security reporting guidance. Never commit .env, database files, access tokens, or provider credentials. IRIS does not need a Yahoo API key for the current adapter; do not add secrets to source files.
