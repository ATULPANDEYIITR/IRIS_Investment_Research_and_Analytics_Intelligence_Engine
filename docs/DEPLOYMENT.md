# Deployment Guide

## Local process

Install requirements.txt, choose a provider, set IRIS_DATABASE_PATH to a writable directory, and run:

    uvicorn main:app --host 127.0.0.1 --port 8000

Keep the service bound to localhost unless a trusted access-control layer is in front of it. Use a process supervisor for restart policies and log collection.

## Docker Compose

1. Copy .env.example to .env.
2. Keep IRIS_DATA_PROVIDER=demo for an offline-safe demonstration or set yahoo for upstream historical data.
3. Build and start:

    docker compose build
    docker compose up -d

4. Open http://127.0.0.1:8000 and check http://127.0.0.1:8000/api/health.
5. Stop with docker compose down. The named iris-data volume remains and is not deleted by this command.

The Compose port mapping binds to 127.0.0.1 on the host. To use a different local port, set IRIS_PORT before running Compose. The application container runs as a non-root user and stores its SQLite database in /app/data. The container filesystem is read-only except for temporary storage and the persistent data volume.

The base container installs dependencies from requirements.txt. When using the Yahoo provider inside Docker, build an image that also installs yfinance before setting IRIS_DATA_PROVIDER=yahoo.

## Reverse proxy or managed platform

Do not publish the unauthenticated application directly. Put a trusted authentication gateway, VPN, or private network in front of it; restrict who can reach /api/*; configure TLS at the trusted edge; and persist /app/data. Review request limits, backups, monitoring, and incident response for the target environment. Browser security headers are defense in depth, not a substitute for authentication.

No hosting provider, domain, DNS, database service, or paid resource is provisioned by this repository. Deployment requires an environment and credentials owned by the operator.

## Database backup

Stop writes or use SQLite's online backup mechanism before copying the database. The Compose named volume is persistent across container replacement but is not a backup. Test restores before relying on it.
