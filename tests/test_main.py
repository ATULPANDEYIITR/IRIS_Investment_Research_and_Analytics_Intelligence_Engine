def test_main_module_exports_fastapi_application() -> None:
    from main import app

    assert app.title.startswith("IRIS")
    assert any(route.path == "/api/health" for route in app.routes)
