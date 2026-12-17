#!/usr/bin/env bash
set -Eeuo pipefail
REPO="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
APP=/opt/pentium-cyber-range
CONF=/etc/pentium-cyber-range
[[ $EUID -eq 0 ]] || { echo "Запусти: sudo bash install.sh"; exit 1; }
. /etc/os-release
[[ "${ID:-}" == ubuntu || "${ID_LIKE:-}" == *debian* ]] || { echo "Поддерживается Ubuntu/Debian"; exit 1; }
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y python3 ca-certificates curl nmap tcpdump tshark
if ! command -v docker >/dev/null 2>&1; then
 install -m 0755 -d /etc/apt/keyrings
 curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
 chmod a+r /etc/apt/keyrings/docker.asc
 echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "${VERSION_CODENAME}") stable" >/etc/apt/sources.list.d/docker.list
 apt-get update
 apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
fi
systemctl enable --now docker
docker compose version >/dev/null
install -d -m 0755 "$APP" "$CONF"
install -m 0644 "$REPO/docker-compose.yml" "$APP/docker-compose.yml"
install -m 0644 "$REPO/app/server.py" "$APP/server.py"
install -d -m 0750 "$APP/evidence"
if [[ ! -s "$CONF/token" ]]; then umask 077; python3 -c 'import secrets;print(secrets.token_urlsafe(32))' >"$CONF/token"; fi
chmod 0600 "$CONF/token"
cat >/etc/systemd/system/pentium-cyber-range.service <<'UNIT'
[Unit]
Description=Pentium Cyber Range Control Panel
After=network.target docker.service
Requires=docker.service
[Service]
Type=simple
User=root
ExecStart=/usr/bin/python3 /opt/pentium-cyber-range/server.py
Restart=on-failure
RestartSec=3
NoNewPrivileges=true
PrivateTmp=true
ProtectHome=true
ProtectSystem=strict
[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable --now pentium-cyber-range
echo "Установка завершена. Токен (сохрани):"
cat "$CONF/token"
echo "На своём ПК: ssh -L 8765:127.0.0.1:8765 USER@SERVER_IP"
echo "Открой http://127.0.0.1:8765"
echo "Лаборатории откроются через отдельный SSH-туннель к портам 8081 или 8082."
