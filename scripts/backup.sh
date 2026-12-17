#!/usr/bin/env bash
set -Eeuo pipefail
DEST="${1:-$HOME/pcr-backups}"
STAMP="$(date +%Y%m%d-%H%M%S)"
OUT="$DEST/pcr-$STAMP.tar.gz"
sudo install -d -m 0700 "$DEST"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
sudo cp -a /etc/pentium-cyber-range "$TMP/config"
sudo cp -a /opt/pentium-cyber-range "$TMP/app"
sudo chown -R "$(id -u):$(id -g)" "$TMP"
tar -czf "$OUT" -C "$TMP" .
chmod 0600 "$OUT"
echo "Backup created: $OUT"
echo "Contains the API token. Store it securely; do not upload it to a public repository."
