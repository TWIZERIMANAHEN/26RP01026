#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="${HOME}/CampusHelp"
GROUP_NAME="campushelp"
APP_USER="campushelp"

echo "[1/4] Creating project group if missing..."
if ! getent group "${GROUP_NAME}" >/dev/null; then
  sudo groupadd "${GROUP_NAME}"
fi

echo "[2/4] Creating service user if missing..."
if ! id "${APP_USER}" >/dev/null 2>&1; then
  sudo useradd --system --create-home --gid "${GROUP_NAME}" --shell /usr/sbin/nologin "${APP_USER}"
fi

echo "[3/4] Creating project directories..."
mkdir -p "${PROJECT_DIR}"/{app,scripts,docker,kubernetes,screenshots,documentation}

echo "[4/4] Applying group ownership and permissions..."
sudo chgrp -R "${GROUP_NAME}" "${PROJECT_DIR}"
chmod -R g+rwX "${PROJECT_DIR}"

echo "Setup completed. Verify users, groups and permissions before recording evidence."
