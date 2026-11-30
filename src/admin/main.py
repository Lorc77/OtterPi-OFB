"""
OFB Admin — FastAPI-App.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from admin.api import config, export, health, import_, preview, releases

app = FastAPI(title="OFB Admin")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5174"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(import_.router)
app.include_router(preview.router)
app.include_router(export.router)
app.include_router(config.router)
app.include_router(releases.router)
app.include_router(health.router)


@app.get("/api/status")
def status() -> dict:
    """Einfacher Status-Endpunkt."""
    return {"status": "ok"}
