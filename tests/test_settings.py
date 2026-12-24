import pytest

from iris.settings import Settings


def test_settings_load_expected_environment_values(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("IRIS_ENV", "production")
    monkeypatch.setenv("IRIS_DATA_PROVIDER", "yahoo")
    monkeypatch.setenv("IRIS_DATABASE_PATH", str(tmp_path / "custom.db"))
    monkeypatch.setenv("IRIS_CACHE_TTL_SECONDS", "120")
    settings = Settings.from_env()
    assert settings.app_env == "production"
    assert settings.data_provider == "yahoo"
    assert settings.database_path == tmp_path / "custom.db"
    assert settings.cache_ttl_seconds == 120
    assert settings.app_name == "IRIS | Investment Research Intelligence"


@pytest.mark.parametrize(
    "key,value",
    [
        ("IRIS_ENV", "staging"),
        ("IRIS_DATA_PROVIDER", "random"),
        ("IRIS_CACHE_TTL_SECONDS", "-1"),
        ("IRIS_CACHE_TTL_SECONDS", "not-a-number"),
        ("IRIS_RISK_FREE_RATE", "4.0"),
    ],
)
def test_invalid_environment_values_are_rejected(monkeypatch, key, value) -> None:
    monkeypatch.setenv(key, value)
    with pytest.raises(ValueError):
        Settings.from_env()
