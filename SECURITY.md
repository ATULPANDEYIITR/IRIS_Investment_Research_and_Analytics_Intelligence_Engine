# Security Policy

## Supported scope

Security fixes are applied to the current default branch. IRIS is a single-workspace research application and does not provide authentication, account isolation, brokerage integration, or secrets management.

## Reporting a vulnerability

Do not publish credentials, private financial information, or an exploitable proof of concept in a public issue. Use GitHub's private vulnerability reporting feature for this repository when enabled by the repository owner. Otherwise, contact the repository maintainer privately through the GitHub profile.

## Deployment guidance

- Keep the service bound to localhost or behind a trusted VPN/authentication gateway.
- Do not expose the unauthenticated watchlist API to the public internet.
- Run the container as the configured non-root user.
- Keep .env, database files, private keys, and credentials out of version control.
- Review upstream provider terms and dependencies before production use.
- Keep runtime and dependencies updated, and monitor provider failures and application logs.

## Data handling

The default mode generates synthetic demo series. SQLite watchlist entries are stored on the host or in the configured persistent volume. The app does not collect brokerage credentials or execute transactions.
