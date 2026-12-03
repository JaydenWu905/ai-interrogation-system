#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
test "$(id -u)" = 0 || { echo 'Run as root'; exit 1; }
for p in python3.10 ffmpeg nginx; do command -v "$p"; done
test ! -e /opt/bilu || { echo 'Existing /opt/bilu; use backup and upgrade procedure'; exit 1; }
sha256sum -c app.sha256
sha256sum -c models.sha256
sha256sum -c wheels.sha256
python3.10 -m venv /opt/bilu/venv
/opt/bilu/venv/bin/pip install --no-index --find-links=wheels -r requirements.lock
/opt/bilu/venv/bin/pip check
/opt/bilu/venv/bin/python -c 'import torch, torchaudio, funasr, docx, soundfile'
python3.10 -m zipfile -e app.zip /opt/bilu
id bilu >/dev/null 2>&1 || useradd --system --create-home --home-dir /var/lib/bilu --shell /sbin/nologin bilu
install -d -o bilu -g bilu -m 700 /var/lib/bilu/run
install -d /opt/bilu/models /usr/share/nginx/bilu /etc/bilu
tar -xf models.tar -C /opt/bilu/models --no-same-owner
chmod -R a+rX /opt/bilu/models
cp -a /opt/bilu/web/. /usr/share/nginx/bilu/
install -m 644 service.env /etc/bilu/service.env
install -m 644 bilu.service /etc/systemd/system/bilu.service
systemctl daemon-reload
echo 'Next: configure Ollama, account and HTTPS as described in the guide.'
