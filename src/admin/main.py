"""
OFB Admin — FastAPI-App.
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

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

# Admin-UI (produktiv): admin-web/dist als statische Dateien ausliefern.
# Im Dev-Betrieb läuft stattdessen der Vite-Dev-Server (Port 5174).
_admin_dist = Path(__file__).resolve().parents[2] / "admin-web" / "dist"
if _admin_dist.is_dir():
    app.mount("/", StaticFiles(directory=_admin_dist, html=True), name="admin-ui")


@app.get("/api/status")
def status() -> dict:
    """Einfacher Status-Endpunkt."""
    return {"status": "ok"}
