"""delivery_bot_hub backend: the API the web UI talks to. Robot access goes through the robot agent (see contracts/)."""

from fastapi import FastAPI

API_VERSION = "0.1.0"

app = FastAPI(
    title="delivery_bot_hub",
    version=API_VERSION,
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
)


@app.get("/api/health")
def health() -> dict[str, str]:
    """Liveness of the backend process (used by the compose health check)."""
    return {"status": "ok", "version": API_VERSION}
