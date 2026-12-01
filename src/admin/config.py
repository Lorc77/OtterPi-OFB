"""
Admin-Konfiguration (max_releases, Pfad zum öffentlichen Daten-Symlink).
"""

import json
import os
from pathlib import Path

CONFIG_FILE = Path("build/admin-config.json")
DEFAULT_MAX_RELEASES = 10
RELEASES_DIR = Path("build/releases")
PUBLIC_DATA_LINK = Path(os.environ.get("OFB_PUBLIC_DATA_LINK", "/var/www/hopfgarten/data"))


def load_max_releases() -> int:
    """Lädt die maximale Anzahl Releases."""
    if CONFIG_FILE.exists():
        data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        return int(data.get("max_releases", DEFAULT_MAX_RELEASES))
    return DEFAULT_MAX_RELEASES


def save_max_releases(value: int) -> None:
    """Speichert die maximale Anzahl Releases."""
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(
        json.dumps({"max_releases": value}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
