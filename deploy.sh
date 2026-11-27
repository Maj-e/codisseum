#!/usr/bin/env bash
# Codisseum — despliegue en un comando.
#   ./deploy.sh up            genera ficheros, levanta CTFd + retos, configura e importa
#   ./deploy.sh build [reto]  sólo regenera los ficheros de los retos (dist/)
#   ./deploy.sh import        re-importa retos y páginas (conserva las resoluciones)
#   ./deploy.sh qr <url>      genera out/qr-liga.png (enlace de invitación de equipo)
#   ./deploy.sh status|logs|down
#   ./deploy.sh backup        exporta la base de datos a out/
#   ./deploy.sh reset         BORRA todo (base de datos, equipos, resoluciones)
set -euo pipefail
cd "$(dirname "$0")"

export HOST_UID="$(id -u)" HOST_GID="$(id -g)"
DC="docker compose"
TOOLS="$DC --profile tools run --rm tools"

ensure_env() {
  if [[ ! -f .env ]]; then
    cp .env.example .env
    while grep -q "__GENERATE__" .env; do
      sed -i "0,/__GENERATE__/s//$(openssl rand -hex 16)/" .env
    done
    echo "→ .env creado con secretos aleatorios (edita PUBLIC_HOST antes del evento)"
  fi
  set -a; source .env; set +a
}

build_tools() { $DC --profile tools build -q tools; }

cmd_build() { build_tools; echo "→ Generando ficheros de los retos"; $TOOLS python tools/build.py "$@"; }

cmd_import() { build_tools; $TOOLS python tools/ctfd_import.py; }

cmd_up() {
  cmd_build
  echo "→ Levantando servicios"
  $DC up -d --build ctfd db cache grutas
  cmd_import
  cat <<EOF

✓ Codisseum en marcha
  Plataforma : http://${PUBLIC_HOST}:${CTFD_PORT}
  Admin      : ${ADMIN_NAME} / ${ADMIN_PASSWORD}   (también en .env)
  SSH grutas : ssh ${GRUTAS_USER}@${PUBLIC_HOST} -p ${SSH_PORT}
EOF
}

case "${1:-up}" in
  up)      ensure_env; cmd_up ;;
  build)   ensure_env; shift; cmd_build "$@" ;;
  import)  ensure_env; cmd_import ;;
  qr)      ensure_env; build_tools; $TOOLS python tools/make_qr.py "${2:-http://${PUBLIC_HOST}:${CTFD_PORT}/register}" ;;
  status)  $DC ps ;;
  logs)    $DC logs -f --tail=100 "${@:2}" ;;
  down)    $DC down ;;
  backup)  ensure_env; mkdir -p out
           f="out/backup-$(date +%Y%m%d-%H%M%S).sql"
           $DC exec -T db mariadb-dump -uroot -p"$DB_ROOT_PASSWORD" ctfd > "$f"; echo "✓ $f" ;;
  reset)   read -rp "Esto borra equipos, resoluciones y configuración. Escribe 'borrar': " a
           [[ "$a" == "borrar" ]] && $DC down -v && echo "✓ Todo borrado" ;;
  *)       sed -n '2,10p' "$0"; exit 1 ;;
esac
