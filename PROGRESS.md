# IRIS Engineering Progress

Updated: 2026-12-24

## Repository preservation and baseline

- Verified repository access; connected GitHub account has admin and push permission.
- Default branch is main. Original starting commit: 69b86afea6d6f638aeb14273eef1cf32d287842c.
- Created and verified backup-before-agent, pointing to the unchanged original commit. The GitHub integration did not expose a tag-creation action, so this is a backup branch, not a tag.
- Inspected the original tree, history, issues, pull requests, and workflow inventory. Initial source was a minimal scaffold with a placeholder test and no CI.

## Completed implementation

- Built a FastAPI application with dependency-injectable app factory and responsive HTML/CSS/JavaScript research dashboard.
- Added deterministic synthetic demo prices and opt-in Yahoo Finance historical data. Provider errors are explicit; there is no silent synthetic fallback.
- Added bounded in-memory history cache and SQLite-backed watchlist CRUD with parameterized SQL.
- Implemented daily returns, CAGR, annualized volatility, maximum drawdown, Sharpe ratio, RSI, and SMA analytics.
- Added explainable research observations and deterministic bear/base/bull contribution scenarios with inflation-adjusted outcomes.
- Added request validation, security response headers, health endpoint, and production-mode API documentation restrictions.
- Added unit/API tests including Yahoo parsing, empty history, timeout handling, data validation, persistence, caching, and scenario bounds.
- Added Dockerfile, localhost-bound Docker Compose, non-root container, persistent volume, CI, Dependabot, .env.example, .gitignore, README, CHANGELOG, PLAN, SECURITY, and architecture/deployment docs.
- Kept the existing src directory and main.py entry path. Replaced the placeholder test with a launcher smoke test.

## Local verification

- python -m compileall -q iris main.py tests: passed.
- python -m pytest -q: 46 passed.
- node --check iris/web/static/app.js: passed.
- FastAPI smoke checks: homepage, health, dashboard, asset history, research, static assets, and scenario endpoints returned HTTP 200.
- Browser checks: dashboard, chart, research desk, risk lab, and watchlist interactions worked against deterministic mocked API responses; no JavaScript errors.
- Responsive checks at 320, 360, 390, 430, 768, 1024, 1280, and 1440 pixel widths: no horizontal document overflow.
- Python wheel build and static-asset inclusion inspection: passed.
- Common credential-pattern scan: no secret-like values found. Environment files, private keys, local databases, and runtime data are ignored.
- Isolated worktree whitespace/diff check: passed.

Browser interaction checks used mocked responses for presentation behaviour; API behavior was separately verified through FastAPI TestClient.

## Remote commits on main

1. f30c1f937a7f202b147c1a698fade254b80931c8 — feat: implement IRIS research and analytics workspace
2. 68de077e21c4cfe5d27e7d0c80cf3f37e2a131d5 — feat: add responsive IRIS research dashboard
3. 39a39739acf5ed16d7322c553b42f3603f3ed490 — ci: add automated quality gates and container deployment
4. f92d60ecca83ddc1f08648ab858414636f97091b — docs: document IRIS architecture and operations
5. 58f8c92d5ca8fa925ba48d5bf0bc75c8347a4491 — fix(ci): correct workflow matrix expressions
6. 091f3901716aef0ec7edda2575c9403da5108f74 — fix: align research periods and preserve launcher coverage
7. 1a6793d1d8c4c44e7aa98f7c8b271c88990d868f — fix(ci): resolve lint diagnostics and strict zip checks
8. 6bcfafa789610d4b0da48e59f9f83db7deb6e90b — fix(ui): prevent mobile toolbar overflow
9. ee81e9346e2b8716956d3064fdc9afb60f49217c — chore(ci): update GitHub Actions to Node 24 releases
10. 4efe252c185954ac2db921ea16d7f7656da5668a — test: cover Yahoo market data adapter failures
11. 4777a7c6a74c65e02a66ca97df3e2ffcd4d48e9a — fix(test): use Python 3.11 UTC datetime constant

All updates used non-force expected-head ref updates. No history was rewritten and no existing user data or production resource was deleted.

## CI and maintenance

- GitHub Actions workflow is enabled and runs Python 3.11, 3.12, and 3.13 lint/tests, pip-audit, and Docker image build.
- Earlier complete run 51502050519 on commit 1a6793d passed on all three Python versions (43 tests per version), Ruff, pip-audit (no known vulnerabilities reported), and Docker image build.
- Final-source run 51503508530 on commit 4777a7c started. Python 3.13 and 3.12 each passed Ruff and all 46 tests. At the time of this update, Python 3.11, dependency audit, and container build were still queued; latest-head overall CI is therefore not yet recorded as fully passed.
- The workflow now uses actions/checkout@v7 and actions/setup-python@v7.
- Dependabot's Actions update PRs were superseded by direct updates on main and closed. The proposed yfinance 1.x major range expansion was not adopted because the optional Yahoo adapter had not yet been tested against that major line; its PR was closed with this rationale.
- No repository issues remain open; the bot-generated PRs from this run are closed.

## Decisions and boundaries

- SQLite is used for a personal/low-concurrency workspace; no paid or external database service was added.
- Default data is synthetic and visibly labeled. Yahoo Finance is opt-in and represents upstream historical data, not a streaming quote feed.
- The app does not execute trades, connect to brokerages, or provide personalized investment advice.
- Docker Compose binds to localhost by default. The app has no built-in authentication or tenant isolation and must not be exposed to untrusted networks.
- No deployment target, domain, DNS, or deploy credential was present; no public deployment was attempted.

## Pending verification and constraints

- Confirm completion of workflow run 51503508530 for the final source head. Python 3.11, audit, and container jobs were queued when this file was updated.
- Docker Engine/Compose were unavailable in the local execution environment. GitHub CI has built the image, but a live container/Compose runtime was not exercised locally.
- Yahoo upstream connectivity and current real-market responses were not verified from the network-restricted local environment.
- Local git clone was blocked by DNS. GitHub Actions did perform fresh checkouts in its successful CI run.
- Add authentication/authorization or a trusted gateway and tenant isolation before any shared or public deployment.
- The integration does not expose tag/release creation. Original state is preserved in backup-before-agent.

## Next steps

1. Verify the remaining jobs in final-source GitHub Actions run 51503508530.
2. Run Docker Compose on a Docker-enabled host.
3. Add a trusted authentication boundary before network-public deployment.
4. Create a release tag through a tag-capable Git credential or workflow when available.
