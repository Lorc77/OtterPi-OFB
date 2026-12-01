"""
Import-Endpunkte (Pfad und Upload).
"""

import tempfile
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel

from admin import state
from importers import Gedcom551Importer

router = APIRouter()


class ImportRequest(BaseModel):
    """Anfrage für den Import (Pfad)."""

    path: str


def _report_dict(report) -> dict:
    """Baut das Antwort-Dict aus dem ImportReport."""
    return {
        "persons": report.persons,
        "families": report.families,
        "events": report.events,
        "sources": report.sources,
        "places": report.places,
        "relations": report.relations,
        "citations": report.citations,
        "status": report.status,
        "unknown_tags": report.unknown_tags,
        "parser_errors": report.parser_errors,
        "validation_errors": report.validation_errors,
    }


@router.post("/api/import")
def import_gedcom(req: ImportRequest) -> dict:
    """Importiert eine GEDCOM-Datei von einem Pfad."""
    importer = Gedcom551Importer()
    try:
        ofb, report = importer.import_file(req.path)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Datei nicht gefunden: {req.path}") from None
    state.ofb = ofb
    state.report = report
    return _report_dict(report)


@router.post("/api/import/upload")
async def import_gedcom_upload(file: Annotated[UploadFile, File()]) -> dict:
    """Importiert eine hochgeladene GEDCOM-Datei."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="Kein Dateiname")
    if not file.filename.lower().endswith((".ged", ".gedcom")):
        raise HTTPException(status_code=400, detail="Nur .ged/.gedcom erlaubt")
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Leere Datei")
    with tempfile.NamedTemporaryFile(delete=False, suffix=".ged") as tmp:
        tmp.write(content)
        tmp_path = tmp.name
    try:
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(tmp_path)
    finally:
        Path(tmp_path).unlink(missing_ok=True)
    state.ofb = ofb
    state.report = report
    return _report_dict(report)
