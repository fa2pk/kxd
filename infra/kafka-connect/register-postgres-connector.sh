#!/usr/bin/env bash
set -euo pipefail

CONNECT_URL="${CONNECT_URL:-http://localhost:8083}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

curl -sS -X PUT \
  -H 'Content-Type: application/json' \
  --data @"${SCRIPT_DIR}/postgres-connector.json" \
  "${CONNECT_URL}/connectors/postgres-app-connector/config"

echo
echo "Connector postgres-app-connector is configured."
