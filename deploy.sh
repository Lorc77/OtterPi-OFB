#!/bin/bash
set -e

cd /opt/otterpi-ofb

PUBLIC_URL="https://hopfgarten.makki.route64.de/"

# Zustand vor dem Pull merken
PYPROJECT_BEFORE=$(sha256sum pyproject.toml | cut -d' ' -f1)
WEB_LOCK_BEFORE=$(sha256sum web/package-lock.json | cut -d' ' -f1)
ADMIN_LOCK_BEFORE=$(sha256sum admin-web/package-lock.json | cut -d' ' -f1)

# 1. Repo aktualisieren
git pull

# 2. Python-Abhängigkeiten (nur wenn pyproject.toml sich geändert hat)
PYPROJECT_AFTER=$(sha256sum pyproject.toml | cut -d' ' -f1)
if [ "$PYPROJECT_BEFORE" != "$PYPROJECT_AFTER" ]; then
    echo "→ pyproject.toml geändert: pip install"
    .venv/bin/pip install -e ".[admin]"
else
    echo "→ pyproject.toml unverändert: pip install übersprungen"
fi

# 3. Build öffentliche App
cd web
WEB_LOCK_AFTER=$(sha256sum package-lock.json | cut -d' ' -f1)
if [ ! -d node_modules ] || [ "$WEB_LOCK_BEFORE" != "$WEB_LOCK_AFTER" ]; then
    echo "→ web/package-lock.json geändert oder node_modules fehlt: npm install"
    /opt/node-v24.22.1/bin/npm install
else
    echo "→ web/package-lock.json unverändert: npm install übersprungen"
fi
/opt/node-v24.22.1/bin/npm run build
cd ..

# 4. Build Admin-UI
cd admin-web
ADMIN_LOCK_AFTER=$(sha256sum package-lock.json | cut -d' ' -f1)
if [ ! -d node_modules ] || [ "$ADMIN_LOCK_BEFORE" != "$ADMIN_LOCK_AFTER" ]; then
    echo "→ admin-web/package-lock.json geändert oder node_modules fehlt: npm install"
    /opt/node-v24.22.1/bin/npm install
else
    echo "→ admin-web/package-lock.json unverändert: npm install übersprungen"
fi
/opt/node-v24.22.1/bin/npm run build
cd ..

# 5. Deploy öffentliche App (ohne data/ — die Daten bleiben)
# Hinweis: --exclude data (ohne Slash) schützt auch den Symlink data.
sudo rsync -a --delete --exclude data web/dist/ /var/www/hopfgarten/

# 5b. Symlink wiederherstellen, falls fehlend oder defekt
if [ ! -e /var/www/hopfgarten/data ]; then
    LATEST_RELEASE=$(ls -1d /opt/otterpi-ofb/build/releases/*/ 2>/dev/null | sort | tail -1)
    if [ -n "$LATEST_RELEASE" ]; then
        echo "→ Symlink /var/www/hopfgarten/data fehlt, setze auf $(basename "$LATEST_RELEASE")"
        sudo -u makki ln -sfn "${LATEST_RELEASE%/}" /var/www/hopfgarten/data
    else
        echo "WARNUNG: Kein Release vorhanden. Bitte im Admin importieren + exportieren."
    fi
fi

# 6. Admin neu starten (liefert admin-web/dist/ aus)
sudo systemctl restart otterpi-ofb-admin

# 7. Health-Check (Admin) – mit Retry (App braucht ~6 s zum Start)
if command -v curl > /dev/null; then
    for i in $(seq 1 15); do
        if curl -fsS http://127.0.0.1:8001/api/health > /dev/null 2>&1; then
            break
        fi
        sleep 1
    done
    if ! curl -fsS http://127.0.0.1:8001/api/health > /dev/null 2>&1; then
        echo "FEHLER: Admin antwortet nicht auf /api/health"
        sudo systemctl status otterpi-ofb-admin --no-pager
        exit 1
    fi
fi

# 8. Health-Check (öffentliche Seite)
if command -v curl > /dev/null && ! curl -fsS -o /dev/null "$PUBLIC_URL"; then
    echo "FEHLER: Öffentliche Seite antwortet nicht: $PUBLIC_URL"
    exit 1
fi

echo "Deploy fertig."