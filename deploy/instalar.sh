#!/usr/bin/env bash
# instalar.sh — deja «Escuelas en buen estado» lista en este equipo.
#
#   deploy/instalar.sh              # .env, códigos de acceso, página armada y carpeta web (no toca el sistema)
#   deploy/instalar.sh --systemd    # además instala y arranca el servicio de usuario del servidor de solicitudes
#
# No usa sudo. La ruta de nginx la pone quien administra el servidor (deploy/nginx-escuelas.conf.plantilla).
set -euo pipefail
RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$RAIZ"
PY="${PYTHON:-python3}"
"$PY" -c 'import sys; assert sys.version_info >= (3, 9), "hace falta Python 3.9 o más nuevo"'

if [ ! -f .env ]; then
  cp .env.ejemplo .env
  echo "Se creó .env a partir de .env.ejemplo (revisar puerto y rutas)."
fi
set -a; . ./.env; set +a

"$PY" herramientas/codigos_acceso.py > /dev/null   # crea los códigos la primera vez; si ya existen, no los cambia
echo "Códigos de acceso: ${ESCUELAS_CODIGOS:-config/codigos_acceso.txt} (no se publican; se entregan a cada persona)."
"$PY" herramientas/armar.py
"$PY" herramientas/publicar.py

if [ "${1:-}" = "--systemd" ]; then
  destino="$HOME/.config/systemd/user"
  mkdir -p "$destino"
  sed -e "s|@RAIZ@|$RAIZ|g" -e "s|@PYTHON@|$(command -v "$PY")|g" deploy/escuelas-solicitudes.service.plantilla > "$destino/escuelas-solicitudes.service"
  systemctl --user daemon-reload
  systemctl --user enable --now escuelas-solicitudes
  echo "Servicio escuelas-solicitudes en marcha. Comprobar: curl -s http://127.0.0.1:${ESCUELAS_PUERTO:-8813}/api/estado"
else
  echo "Listo. Para probar: ./iniciar.sh  (o deploy/instalar.sh --systemd para dejarlo como servicio)"
fi
