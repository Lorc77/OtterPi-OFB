"""
Health-Check-Endpunkt.
"""

import shutil
import sys

from fastapi import APIRouter

from admin import state
from admin.services.releases import list_releases

router = APIRouter()


@router.get("/api/health")
def health() -> dict:
    """System-Status (Disk, Import, Releases)."""
    usage = shutil.disk_usage(".")
    releases = list_releases()
    return {
        "python": sys.version.split()[0],
        "disk_free_gb": round(usage.free / (1024**3), 2),
        "disk_total_gb": round(usage.total / (1024**3), 2),
        "import_loaded": state.ofb is not None,
        "import_persons": state.ofb.person_count if state.ofb else 0,
        "import_families": state.ofb.family_count if state.ofb else 0,
        "release_count": len(releases),
        "latest_release": releases[0]["name"] if releases else None,
    }
