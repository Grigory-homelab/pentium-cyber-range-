#!/usr/bin/env bash
set -u
echo "=== Pentium Cyber Range Doctor ==="
echo
for c in python3 docker; do
  if command -v "$c" >/dev/null 2>&1; then printf '[OK] %s: %s\n' "$c" "$(command -v "$c")"; else echo "[MISS] $c"; fi
done
echo
if command -v docker >/dev/null 2>&1; then
  docker --version
  docker compose version 2>/dev/null || echo "[WARN] Docker Compose plugin unavailable"
  docker info >/dev/null 2>&1 && echo "[OK] Docker daemon reachable" || echo "[WARN] Docker daemon unavailable or permission denied"
fi
echo
free -h 2>/dev/null || true
df -h / 2>/dev/null || true
echo
systemctl is-active pentium-cyber-range 2>/dev/null || true
systemctl is-active docker 2>/dev/null || true
echo
ss -lnt 2>/dev/null | grep -E ':(8765|8081|8082|8083)\\b' || echo "No range ports currently listening"
echo
if [ -f /etc/pentium-cyber-range/token ]; then
  [ "$(stat -c '%a' /etc/pentium-cyber-range/token 2>/dev/null)" = "600" ] && echo "[OK] token permissions 0600" || echo "[WARN] check token file permissions"
else
  echo "[INFO] token not installed"
fi
