#!/usr/bin/env bash
set -euo pipefail
[[ $EUID -eq 0 ]] || { echo 'Запусти: sudo bash uninstall.sh'; exit 1; }
systemctl disable --now pentium-cyber-range 2>/dev/null || true
rm -f /etc/systemd/system/pentium-cyber-range.service
systemctl daemon-reload
rm -rf /opt/pentium-cyber-range /etc/pentium-cyber-range
echo 'Удалено. Docker и образы контейнеров сохранены.'
