#!/usr/bin/env bash
set -euo pipefail

# Runtime settings come from environment variables rather than hardcoded hosts.
APP_DIR="${APP_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}"
HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8080}"
WORKERS="${WORKERS:-2}"
PID_FILE="${PID_FILE:-${APP_DIR}/gunicorn.pid}"

cd "${APP_DIR}"

if [[ -d "${APP_DIR}/.venv/bin" ]]; then
  # shellcheck disable=SC1091
  source "${APP_DIR}/.venv/bin/activate"
fi

if ! command -v gunicorn >/dev/null 2>&1; then
  echo "ERROR: gunicorn is not installed in the active environment." >&2
  exit 1
fi

if [[ -f "${PID_FILE}" ]]; then
  OLD_PID="$(cat "${PID_FILE}")"
  if kill -0 "${OLD_PID}" >/dev/null 2>&1; then
    echo "Stopping previous Gunicorn process (${OLD_PID})..."
    kill "${OLD_PID}"
    sleep 2
  fi
  rm -f "${PID_FILE}"
fi

echo "Starting Gunicorn on ${HOST}:${PORT} with ${WORKERS} workers..."
exec gunicorn "app:app" \
  --workers "${WORKERS}" \
  --bind "${HOST}:${PORT}" \
  --pid "${PID_FILE}" \
  --access-logfile - \
  --error-logfile -
