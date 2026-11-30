"""
Import-Endpunkt.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from admin import state
from importers import Gedcom551Importer

router = APIRouter()


class ImportRequest(BaseModel):
    """Anfrage für den Import."""

    path: str


@router.post("/api/import")
def import_gedcom(req: ImportRequest) -> dict:
    """Importiert eine GEDCOM-Datei."""
    importer = Gedcom551Importer()
    try:
        ofb, report = importer.import_file(req.path)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Datei nicht gefunden: {req.path}") from None
    state.ofb = ofb
    state.report = report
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
