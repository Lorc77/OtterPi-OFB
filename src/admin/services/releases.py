"""
Release-Verwaltung (Liste, Pruning).
"""

import os
import shutil

from admin.config import RELEASES_DIR, load_max_releases


def list_releases() -> list[dict]:
    """Listet die Releases (neueste zuerst)."""
    if not RELEASES_DIR.exists():
        return []
    releases = []
    for d in sorted(RELEASES_DIR.iterdir(), reverse=True):
        if d.is_dir():
            releases.append({"name": d.name, "path": str(d)})
    return releases


def prune_releases() -> None:
    """Löscht alte Releases (behält die letzten max_releases)."""
    if not RELEASES_DIR.exists():
        return
    max_releases = load_max_releases()
    dirs = sorted([d for d in RELEASES_DIR.iterdir() if d.is_dir()], reverse=True)
    for d in dirs[max_releases:]:
        shutil.rmtree(d)


def activate_release(name: str) -> None:
    """Aktiviert ein Release (Symlink 'current')."""
    release_dir = RELEASES_DIR / name
    if not release_dir.is_dir():
        raise ValueError(f"Release nicht gefunden: {name}")
    current = RELEASES_DIR.parent / "current"
    if current.exists() or current.is_symlink():
        current.unlink()
    os.symlink(release_dir, current, target_is_directory=True)


def get_active_release() -> str | None:
    """Liefert das aktive Release (Symlink)."""
    current = RELEASES_DIR.parent / "current"
    if current.is_symlink():
        return current.resolve().name
    return None
