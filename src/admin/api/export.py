"""
Export-Endpunkt.
"""

from datetime import datetime

from fastapi import APIRouter, HTTPException

from admin import state
from admin.api.preview import PreviewRequest, build_config
from admin.config import RELEASES_DIR
from admin.services.releases import prune_releases
from exporters import JsonExportConfig, JsonExporter
from filters import PrivacyFilter

router = APIRouter()


@router.post("/api/export")
def export(req: PreviewRequest) -> dict:
    """Exportiert die Daten als JSON (neues Release)."""
    if state.ofb is None:
        raise HTTPException(status_code=400, detail="Kein Import vorhanden")
    config = build_config(req)
    result = PrivacyFilter(config).apply(state.ofb)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    release_dir = RELEASES_DIR / timestamp
    release_dir.mkdir(parents=True, exist_ok=True)
    exporter = JsonExporter(JsonExportConfig())
    exporter.export(state.ofb, result, release_dir)
    prune_releases()
    return {
        "release": timestamp,
        "path": str(release_dir),
        "excluded_persons": len(result.excluded_persons),
        "excluded_events": len(result.excluded_events),
        "excluded_families": len(result.excluded_families),
    }
