#!/usr/bin/env bash
# iniciar.sh — arma la página y levanta el servidor de solicitudes en primer plano (para probar en este equipo).
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
[ -f .env ] || cp .env.ejemplo .env
set -a; . ./.env; set +a
PY="${PYTHON:-python3}"
"$PY" herramientas/armar.py
"$PY" herramientas/publicar.py
exec "$PY" servidor/servidor_solicitudes.py "$@"
