from iris.database import Database


def test_watchlist_persistence_and_idempotency(tmp_path) -> None:
    database = Database(tmp_path / "iris.db")
    database.initialize()
    assert len(database.list_watchlist()) == 5
    assert database.add_symbol("GOOGL") is True
    assert database.add_symbol("GOOGL") is False
    assert database.remove_symbol("GOOGL") is True
    assert database.remove_symbol("GOOGL") is False
    database.initialize()
    assert {item["symbol"] for item in database.list_watchlist()} == {"SPY", "QQQ", "AAPL", "MSFT", "NVDA"}
