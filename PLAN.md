# IRIS Delivery Plan

## Definition of done

- [x] Preserve the original repository state before editing.
- [x] Identify the product purpose and keep implementation within investment research and analytics.
- [x] Provide a responsive dashboard and keyboard-accessible controls.
- [x] Distinguish synthetic demo series from upstream market data.
- [x] Provide an explicit Yahoo Finance adapter; do not silently fabricate upstream data.
- [x] Implement return, growth, volatility, drawdown, Sharpe, RSI, and moving-average calculations.
- [x] Persist watchlist changes in SQLite using parameterized statements.
- [x] Validate inputs and return explicit errors for unavailable upstream data.
- [x] Provide descriptive research observations and visible analytical limitations.
- [x] Provide deterministic, input-bounded scenario analysis.
- [x] Add unit and API tests for normal, boundary, and invalid inputs.
- [x] Add container, health-check, ignore, and CI configuration.
- [x] Document setup, configuration, usage, architecture, deployment, and troubleshooting.
- [ ] Verify a successful GitHub Actions run on the pushed default branch.
- [ ] Run the Docker image and Compose stack in a Docker-enabled environment.
- [ ] Add authentication and tenant isolation before any network-public deployment.
- [ ] Create the requested Git tag/release (tag creation is not available through the connected GitHub integration).

## Prioritized milestones

1. **Foundation and safety:** preserve the original commit; establish configuration, persistence, and provider boundaries.
2. **Analytics core:** implement pure, testable metrics and deterministic scenarios.
3. **Application layer:** expose validated FastAPI endpoints and explicit error responses.
4. **Research experience:** build the responsive dashboard, asset desk, watchlist, and risk lab.
5. **Quality and operations:** add tests, CI, containerization, health checks, security headers, and complete documentation.
6. **Release verification:** verify remote CI, container execution, authentication boundary, and release metadata where access permits.

## Implementation decisions

- SQLite is the local persistence layer because the starter repository had no external database configuration.
- Demo data is synthetic and clearly identified. Yahoo Finance is opt-in and provider errors are surfaced, never silently replaced by demo data.
- The UI uses static HTML, CSS, and vanilla JavaScript to avoid an unrelated front-end toolchain.
- The risk lab is deterministic sensitivity analysis, not a stochastic prediction or investment recommendation.
- No trading, brokerage, multi-user account, or paid-service capability is introduced.
