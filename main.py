"""IRIS application entry point and backward-compatible launcher."""

from iris.api import create_app

app = create_app()


def main() -> None:
    """Run the local ASGI server."""
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=False)


if __name__ == "__main__":
    main()
