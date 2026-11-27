# Codisseum — Los Juegos Píticos de Simia IV

CTF para principiantes sobre [CTFd](https://ctfd.io) (equipos, pistas de pago, prerrequisitos),
con un reto SSH propio. Todo se despliega con un comando.

## Despliegue

Requisitos: Docker + Docker Compose v2. Nada más (Python y sus librerías van dentro de un contenedor).

```bash
./deploy.sh up
```

La primera vez crea `.env` con secretos aleatorios, genera los ficheros de los retos, levanta
CTFd + MariaDB + Redis + el SSH de las Grutas, hace el asistente de configuración de CTFd e importa
retos y la página `/reglas`. Al final imprime la URL y la contraseña de admin.

**Antes del evento:** pon en `.env` `PUBLIC_HOST` = IP/dominio del servidor y relanza `./deploy.sh import`.

| Comando | Qué hace |
|---|---|
| `./deploy.sh up` | Todo (idempotente, se puede relanzar) |
| `./deploy.sh build [reto]` | Regenera los ficheros `dist/` |
| `./deploy.sh import` | Sube los cambios de `challenge.yml` / `pages/` (conserva resoluciones) |
| `./deploy.sh qr <url>` | QR para entrar en la liga → `out/qr-liga.png` |
| `./deploy.sh backup` | Volcado de la base de datos en `out/` |
| `./deploy.sh status` / `logs [servicio]` / `down` | Operación |
| `./deploy.sh reset` | Borra **todo** (equipos, resoluciones, config) |

## Retos

| Reto | Cat. | Autor | Pts | Fichero |
|---|---|---|---|---|
| El Eco de Delfos (ROT13) | Crypto | Sergey | 100 | — |
| La Melodía de Apolo (Vigenère, clave del anterior) | Crypto | Sergey | 200 | — |
| El Eco del Oráculo (Morse) | Misc | Miguel | 100 | — |
| El Canto Visual de Apolo (espectrograma) | Stego | Juan | 150 | generado |
| El Velo de la Invitación (texto en color casi invisible) | Forensics | Matteo | 100 | generado |
| La Sombra del Autor (metadatos) | Forensics | Matteo | 100 | misma imagen |
| El Pergamino Infinito de las Musas (grep) | Forensics | — | 100 | generado |
| La Ofrenda de la Serpiente (magic bytes) | Forensics | — | 150 | generado |
| Las Grutas de la Fócida (find por SSH) | Linux | — | 200 | contenedor `grutas` |
| Allí Donde el Metal Adopta Forma Divina (Poseidón, Málaga) | OSINT | Luis | 200 | **falta la imagen** |
| El Eco de la Zona Nula (SSTV) | Stego | — | 250 | generado, **oculto: borrador** |

Cada reto está en `challenges/<categoría>/<reto>/`:

- `challenge.yml` — enunciado, flag, pistas, puntos (formato compatible con `ctfcli`)
- `gen.py` — genera los ficheros del jugador en `dist/` (determinista)
- `SOLUTION.md` — solución para organizadores (**no se sube**)

Añadir un reto = crear una carpeta con su `challenge.yml` y lanzar `./deploy.sh import`.
En `description` y `connection_info` se pueden usar variables de `.env`: `{{PUBLIC_HOST}}`, `{{SSH_PORT}}`…

## Pendiente

- [ ] **Geolocalización:** poner la foto de la estatua en `challenges/osint/geolocalizacion/dist/simbolo.jpg` (sin GPS: `exiftool -all= simbolo.jpg`).
- [ ] **Zona Nula:** enunciado y flag reinventados (se perdieron). Revisar y poner `state: visible`.
- [ ] **Invitación:** si se recupera el diseño original → `challenges/forensics/velo-invitacion/assets/invitacion_base.png` y `./deploy.sh build && ./deploy.sh import`.
- [ ] Reglas: fijar el tiempo del "apoyo de la grada" en `pages/reglas.md`.
- [ ] Ver `docs/checklist-dia-D.md`.

## Notas

- Las flags siguen todas el formato `flag{...}` (en las notas antiguas algunas eran `42CTF{...}`; se han unificado y los textos cifrados se han regenerado).
- En CTFd un equipo **no puede comprar una pista con 0 puntos**: las pistas sólo se desbloquean después de resolver algo.
- El SSH de las Grutas es compartido entre todos: sistema de ficheros de sólo lectura, sin forwarding, límites de CPU/RAM/procesos, y en una red separada de CTFd.
