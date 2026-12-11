#!/usr/bin/env bash
# secur0 CTF — despliegue en un comando (macOS, Linux y Windows con Git Bash / WSL).
#   ./deploy.sh up            genera ficheros, levanta CTFd + retos, configura e importa
#   ./deploy.sh build [reto]  sólo regenera los ficheros de los retos (dist/)
#   ./deploy.sh import        re-importa retos y páginas (conserva las resoluciones)
#   ./deploy.sh qr <url>      genera out/qr-registro.png (enlace de registro/invitación)
#   ./deploy.sh status|logs|down
#   ./deploy.sh backup        exporta la base de datos a out/
#   ./deploy.sh reset         BORRA todo (base de datos, jugadores, resoluciones)
set -euo pipefail
cd "$(dirname "$0")"

# En Git Bash / MSYS2 en Windows:
# 1) Evita que MSYS reescriba argumentos de contenedores (ej. /work -> C:/Program Files/Git/work).
# 2) id -u en MSYS devuelve UIDs altos (>65535) o falla; forzamos 1000:1000 para el contenedor.
export MSYS_NO_PATHCONV=1
export MSYS2_ARG_CONV_EXCL="*"
case "${OSTYPE:-}" in
  msys*|cygwin*|win32*)
    export HOST_UID=1000 HOST_GID=1000
    ;;
  *)
    export HOST_UID="$(id -u 2>/dev/null || echo 1000)"
    export HOST_GID="$(id -g 2>/dev/null || echo 1000)"
    ;;
esac

DC="docker compose"
TOOLS="$DC --profile tools run --rm tools"

rand_hex16() {
  if command -v openssl >/dev/null 2>&1; then
    openssl rand -hex 16
  elif [[ -r /dev/urandom ]]; then
    od -An -N16 -tx1 /dev/urandom | tr -d ' \n'
  else
    date +%s%N | sha256sum | cut -c1-32
  fi
}

check_docker() {
  if ! command -v docker >/dev/null 2>&1; then
    echo "✗ Docker no está instalado o no está en el PATH." >&2
    echo "  - macOS   : brew install --cask orbstack  (o Docker Desktop)" >&2
    echo "  - Windows : Instala Docker Desktop y activa la integración con WSL2" >&2
    echo "  - Linux   : Instala Docker Engine + plugin docker-compose" >&2
    exit 1
  fi
  if ! docker info >/dev/null 2>&1; then
    echo "✗ El motor de Docker no está en ejecución. Abre Docker Desktop / OrbStack / el servicio docker e inténtalo de nuevo." >&2
    exit 1
  fi
}

ensure_env() {
  if [[ ! -f .env ]]; then
    local content
    content="$(tr -d '\r' < .env.example)"
    while [[ "$content" == *"__GENERATE__"* ]]; do
      content="${content/__GENERATE__/$(rand_hex16)}"
    done
    printf '%s\n' "$content" > .env
    echo "→ .env creado con secretos aleatorios (edita PUBLIC_HOST antes del evento)"
  else
    # Limpia posibles saltos de línea CRLF si se editó en Windows con Notepad
    local clean
    clean="$(tr -d '\r' < .env)"
    printf '%s\n' "$clean" > .env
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

✓ ${CTF_NAME:-secur0 CTF} en marcha
  Plataforma : http://${PUBLIC_HOST}:${CTFD_PORT}
  Admin      : ${ADMIN_NAME} / ${ADMIN_PASSWORD}   (también en .env)
  SSH aljibe : ssh ${GRUTAS_USER}@${PUBLIC_HOST} -p ${SSH_PORT}
EOF
}

case "${1:-up}" in
  up)      ensure_env; check_docker; cmd_up ;;
  build)   ensure_env; check_docker; shift; cmd_build "$@" ;;
  import)  ensure_env; check_docker; cmd_import ;;
  qr)      ensure_env; check_docker; build_tools; $TOOLS python tools/make_qr.py "${2:-http://${PUBLIC_HOST}:${CTFD_PORT}/register}" ;;
  status)  check_docker; $DC ps ;;
  logs)    check_docker; shift; $DC logs -f --tail=100 "$@" ;;
  down)    check_docker; $DC down ;;
  backup)  ensure_env; check_docker; mkdir -p out
           f="out/backup-$(date +%Y%m%d-%H%M%S).sql"
           $DC exec -T db mariadb-dump -uroot -p"$DB_ROOT_PASSWORD" ctfd > "$f"; echo "✓ $f" ;;
  reset)   check_docker
           read -rp "Esto borra jugadores, resoluciones y configuración. Escribe 'borrar': " a
           [[ "$a" == "borrar" ]] && $DC down -v && echo "✓ Todo borrado" ;;
  *)       sed -n '2,10p' "$0"; exit 1 ;;
esac
