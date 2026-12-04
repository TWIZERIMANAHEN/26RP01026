#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="${1:-/opt/campushelp}"
GROUP_NAME="campushelp"
APP_USER="campushelp"

if [[ "${EUID}" -ne 0 ]]; then
  echo "Run this script as root: sudo $0 [project-directory]" >&2
  exit 1
fi

echo "[1/3] Creating project group if missing..."
if ! getent group "${GROUP_NAME}" >/dev/null; then
  groupadd --system "${GROUP_NAME}"
fi

echo "[2/3] Creating service user if missing..."
if ! id "${APP_USER}" >/dev/null 2>&1; then
  useradd --system --home-dir "${PROJECT_DIR}" --no-create-home \
    --gid "${GROUP_NAME}" --shell /usr/sbin/nologin "${APP_USER}"
fi

echo "[3/3] Creating read-only project directories for the service user..."
install -d -o root -g "${GROUP_NAME}" -m 2750 \
  "${PROJECT_DIR}" \
  "${PROJECT_DIR}/app" \
  "${PROJECT_DIR}/scripts" \
  "${PROJECT_DIR}/kubernetes" \
  "${PROJECT_DIR}/documentation"

echo "Linux account and project directories are ready at ${PROJECT_DIR}."
