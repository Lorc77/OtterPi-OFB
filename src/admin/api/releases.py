"""
Release-Endpunkte.
"""

from fastapi import APIRouter, HTTPException

from admin.services.releases import activate_release, get_active_release, list_releases

router = APIRouter()


@router.get("/api/releases")
def get_releases() -> dict:
    """Listet die Releases + aktives Release."""
    return {
        "releases": list_releases(),
        "active": get_active_release(),
    }


@router.post("/api/releases/{name}/activate")
def activate(name: str) -> dict:
    """Aktiviert ein Release (Rollback)."""
    try:
        activate_release(name)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except OSError as e:
        raise HTTPException(status_code=500, detail=f"Symlink fehlgeschlagen: {e}") from e
    return {"active": name}
