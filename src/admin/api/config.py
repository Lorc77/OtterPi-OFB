"""
Konfigurations-Endpunkt (max_releases).
"""

from fastapi import APIRouter
from pydantic import BaseModel

from admin.config import load_max_releases, save_max_releases

router = APIRouter()


class MaxReleasesModel(BaseModel):
    """Maximale Anzahl Releases."""

    max_releases: int = 10


@router.get("/api/config/max-releases")
def get_max_releases() -> dict:
    """Liefert die maximale Anzahl Releases."""
    return {"max_releases": load_max_releases()}


@router.put("/api/config/max-releases")
def put_max_releases(model: MaxReleasesModel) -> dict:
    """Speichert die maximale Anzahl Releases."""
    save_max_releases(model.max_releases)
    return {"max_releases": load_max_releases()}
