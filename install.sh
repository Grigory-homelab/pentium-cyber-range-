#!/usr/bin/env bash
set -euo pipefail

APP_DIR="/opt/pentium-cyber-range"
ETC_DIR="/etc/pentium-cyber-range"
SERVICE="pentium-cyber-range"

if [[ $EUID -ne 0 ]]; then
  echo "Запусти: sudo bash install.sh"
  exit 1
fi

apt-get update
apt-get install -y python3

install -d -m 0755 "$APP_DIR"
install -d -m 0750 "$ETC_DIR"
install -m 0755 app/server.py "$APP_DIR/server.py"

if [[ ! -s "$ETC_DIR/token" ]]; then
  umask 077
  python3 -c 'import secrets; print(secrets.token_urlsafe(32))' > "$ETC_DIR/token"
fi
chmod 0640 "$ETC_DIR/token"

install -m 0644 systemd/pentium-cyber-range.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now "$SERVICE"

echo
echo "Установлено. Токен (сохрани его):"
cat "$ETC_DIR/token"
echo
echo "Панель слушает только localhost:8765."
echo "На своём ПК выполни: ssh -L 8765:127.0.0.1:8765 USER@SERVER_IP"
echo "Затем открой http://127.0.0.1:8765"
