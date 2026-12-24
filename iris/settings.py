"""Validated, environment-driven application settings."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class Settings:
    app_name: str = "IRIS | Investment Research Intelligence"
    app_env: str = "development"
    database_path: Path = Path("data/iris.db")
    data_provider: str = "demo"
    cache_ttl_seconds: int = 300
    risk_free_rate: float = 0.04

    @classmethod
    def from_env(cls) -> "Settings":
        app_env = os.getenv("IRIS_ENV", "development").strip().lower()
        provider = os.getenv("IRIS_DATA_PROVIDER", "demo").strip().lower()
        if app_env not in {"development", "test", "production"}:
            raise ValueError("IRIS_ENV must be development, test, or production")
        if provider not in {"demo", "yahoo"}:
            raise ValueError("IRIS_DATA_PROVIDER must be demo or yahoo")
        try:
            ttl = int(os.getenv("IRIS_CACHE_TTL_SECONDS", "300"))
            risk_free_rate = float(os.getenv("IRIS_RISK_FREE_RATE", "0.04"))
        except ValueError as exc:
            raise ValueError("Cache TTL and risk-free rate must be numeric") from exc
        if not 0 <= ttl <= 86_400:
            raise ValueError("IRIS_CACHE_TTL_SECONDS must be between 0 and 86400")
        if not -0.05 <= risk_free_rate <= 0.25:
            raise ValueError("IRIS_RISK_FREE_RATE must be between -0.05 and 0.25")
        database_path = Path(os.getenv("IRIS_DATABASE_PATH", "data/iris.db")).expanduser()
        return cls(
            app_name=os.getenv("IRIS_APP_NAME", "IRIS | Investment Research Intelligence"),
            app_env=app_env,
            database_path=database_path,
            data_provider=provider,
            cache_ttl_seconds=ttl,
            risk_free_rate=risk_free_rate,
        )
