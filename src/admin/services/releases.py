"""
Release-Verwaltung (Liste, Pruning, Aktivierung).
"""

import json
import os
import shutil
import sys

from admin.config import PUBLIC_DATA_LINK, RELEASES_DIR, load_max_releases


def list_releases() -> list[dict]:
    """Listet die Releases (neueste zuerst) inkl. Metadaten aus meta.json."""
    if not RELEASES_DIR.exists():
        return []
    releases = []
    for d in sorted(RELEASES_DIR.iterdir(), reverse=True):
        if not d.is_dir():
            continue
        meta: dict = {}
        meta_file = d / "meta.json"
        if meta_file.exists():
            try:
                meta = json.loads(meta_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                meta = {}
        releases.append(
            {
                "name": d.name,
                "path": str(d),
                "person_count": meta.get("person_count"),
                "family_count": meta.get("family_count"),
                "year_min": meta.get("year_min"),
                "year_max": meta.get("year_max"),
                "import_date": meta.get("import_date"),
            }
        )
    return releases


def prune_releases() -> None:
    """Löscht alte Releases (behält die letzten max_releases, nie das aktive)."""
    if not RELEASES_DIR.exists():
        return
    max_releases = load_max_releases()
    active = get_active_release()
    dirs = sorted([d for d in RELEASES_DIR.iterdir() if d.is_dir()], reverse=True)
    keep = {d.name for d in dirs[:max_releases]}
    if active:
        keep.add(active)
    for d in dirs:
        if d.name not in keep:
            shutil.rmtree(d)


def activate_release(name: str) -> None:
    """Aktiviert ein Release (Symlink auf Linux, Kopie auf Windows)."""
    release_dir = RELEASES_DIR / name
    if not release_dir.is_dir():
        raise ValueError(f"Release nicht gefunden: {name}")
    link = PUBLIC_DATA_LINK
    link.parent.mkdir(parents=True, exist_ok=True)
    if sys.platform == "win32":
        # Windows: kopieren statt symlinken (kein Admin nötig)
        if link.exists():
            shutil.rmtree(link)
        shutil.copytree(release_dir, link)
    else:
        # Linux: atomarer Symlink
        tmp = link.with_name(link.name + ".tmp")
        if tmp.exists() or tmp.is_symlink():
            tmp.unlink()
        os.symlink(release_dir.resolve(), tmp, target_is_directory=True)
        os.replace(tmp, link)


def get_active_release() -> str | None:
    """Liefert das aktive Release (Symlink)."""
    link = PUBLIC_DATA_LINK
    if link.is_symlink():
        return link.resolve().name
    return None
