from fastapi import FastAPI


def create_app() -> FastAPI:
    app = FastAPI(title="CIKG", version="0.1.0-dev")

    @app.get("/health/live")
    def live() -> dict[str, str]:
        return {"status": "alive"}

    return app


app = create_app()
