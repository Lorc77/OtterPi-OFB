#!/bin/bash
set -e

# Bestätigung
read -p "Wirklich otterpi-ofb komplett deinstallieren? (ja/nein) " confirm
if [ "$confirm" != "ja" ]; then
    echo "Abgebrochen."
    exit 0
fi

echo "→ Stoppe und entferne Admin-Service"
sudo systemctl stop otterpi-ofb-admin 2>/dev/null || true
sudo systemctl disable otterpi-ofb-admin 2>/dev/null || true
sudo rm -f /etc/systemd/system/otterpi-ofb-admin.service
sudo systemctl daemon-reload

echo "→ Entferne nginx-Site"
sudo rm -f /etc/nginx/sites-enabled/hopfgarten
sudo rm -f /etc/nginx/sites-available/hopfgarten
sudo nginx -t && sudo systemctl reload nginx

echo "→ Zertifikat"
read -p "Zertifikat hopfgarten.makki.route64.de löschen? (ja/nein) " del_cert
if [ "$del_cert" = "ja" ]; then
    sudo certbot delete --cert-name hopfgarten.makki.route64.de --non-interactive || true
fi

echo "→ Entferne Web-Root"
sudo rm -rf /var/www/hopfgarten

echo "→ Entferne Repo"
rm -rf /opt/otterpi-ofb

echo "Deinstallation abgeschlossen."