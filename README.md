# secur0 CTF — Operación Malaka

Plataforma CTF de iniciación para la comunidad **secur0 Málaga**, montada sobre [CTFd](https://ctfd.io) (modo individual, pistas con coste y prerrequisitos) junto con un servidor SSH aislado propio.

Inspirado en la historia oculta de Málaga (la *Malaka* fenicia, el Teatro Romano, los aljibes de la Alcazaba, Gibralfaro y el puerto actual) conectada con una operación moderna de análisis de **secur0**.

---

## Despliegue Multiplataforma (macOS, Linux y Windows)

**Único requisito:** Docker + Docker Compose v2 (Docker Desktop u OrbStack en Mac, Docker Engine en Linux, o Docker Desktop + **Git Bash / WSL2** en Windows). No hace falta instalar Python ni librerías en tu máquina.

```bash
./deploy.sh up
```

> **En Windows:** abre **Git Bash** (incluido con Git for Windows) o una terminal **WSL2** con Docker Desktop abierto y ejecuta el mismo comando `./deploy.sh up`. El script gestiona automáticamente permisos de volúmenes, conversión de rutas MSYS y saltos de línea CRLF.

La primera vez crea `.env` con secretos aleatorios, genera los archivos multimedia/forenses de los retos, levanta CTFd + MariaDB + Redis + el contenedor SSH de los Aljibes, completa el asistente de configuración de CTFd e importa todos los retos y la página `/reglas`. Al terminar muestra en consola la URL y la contraseña de administrador.

**Antes del evento en servidor público:** pon en `.env` `PUBLIC_HOST=<IP-o-dominio>` y ejecuta `./deploy.sh import`.

| Comando | Qué hace |
|---|---|
| `./deploy.sh up` | Despliegue completo (idempotente, se puede relanzar sin perder datos) |
| `./deploy.sh build [reto]` | Regenera los ficheros `dist/` de los retos |
| `./deploy.sh import` | Sincroniza cambios de `challenge.yml` y `pages/` (conserva resoluciones) |
| `./deploy.sh qr [url]` | Genera QR de acceso → `out/qr-registro.png` |
| `./deploy.sh backup` | Volcado SQL de la base de datos en `out/` |
| `./deploy.sh status` / `logs [servicio]` / `down` | Estado, logs en vivo y apagado (conservando datos) |
| `./deploy.sh reset` | **Borra todo** (jugadores, resoluciones, volúmenes y configuración) |

---

## Catálogo de Retos (Operación Malaka)

| Reto | Categoría | Autor | Pts | Archivo / Servicio |
|---|---|---|---|---|
| La Estela de Malaka (ROT13) | Crypto | Sergey | 100 | — |
| El Códice de Gibralfaro (Vigenère, clave del anterior) | Crypto | Sergey | 200 | — |
| Destellos desde La Farola (Morse) | Misc | Miguel | 100 | — |
| Resonancia en la Cavea (espectrograma) | Stego | Juan | 150 | `acustica_teatro.wav` (generado) |
| Tinta Invisible en la Convocatoria (color +3 RGB) | Forensics | Matteo | 100 | `convocatoria_secur0.png` (generado) |
| La Huella del Escriba (metadatos EXIF/PNG) | Forensics | Matteo | 100 | misma imagen |
| El Censo Infinito del Puerto (`grep` en 100k líneas) | Forensics | secur0 | 100 | `censo_portuario.txt` (generado) |
| El Contrabando del Corsario (magic bytes ZIP/JPG) | Forensics | secur0 | 150 | `reliquia_alcazaba.jpg` (generado) |
| Los Aljibes de la Alcazaba (`find` por SSH) | Linux | secur0 | 200 | contenedor `grutas` (`operador@HOST:2222`) |
| El Guardián de Bronce en la Bahía (Poseidón, Málaga) | OSINT | Luis | 200 | `simbolo.jpg` (**falta añadir foto**) |
| Señal Fantasma en Alborán (audio SSTV Martin M1) | Stego | secur0 | 250 | `transmision_alboran.wav` (**oculto por defecto**) |

Cada reto vive en `challenges/<categoría>/<carpeta>/`:

- `challenge.yml` — enunciado, flag, pistas, prerrequisitos y puntos (compatible con `ctfcli`)
- `gen.py` — genera de forma determinista los ficheros descargables en `dist/`
- `SOLUTION.md` — guía de resolución para organizadores (**no se sube a CTFd**)

Para añadir un reto nuevo basta con crear su carpeta con `challenge.yml` y ejecutar `./deploy.sh import`.
En `description` y `connection_info` puedes usar cualquier variable de `.env`: `{{PUBLIC_HOST}}`, `{{SSH_PORT}}`, `{{GRUTAS_USER}}`, etc.

---

## Pendiente antes del evento

- [ ] **OSINT (`geolocalizacion`):** colocar la foto de la estatua en `challenges/osint/geolocalizacion/dist/simbolo.jpg` limpiando antes los metadatos GPS (`exiftool -all= simbolo.jpg`).
- [ ] **SSTV (`eco-zona-nula`):** si queréis incluir *Señal Fantasma en Alborán* en la competición, cambiar `state: hidden` a `state: visible` en su `challenge.yml`.
- [ ] **Cartel personalizado (opcional):** si diseñáis un cartel gráfico propio para la convocatoria, guardadlo como `challenges/forensics/velo-invitacion/assets/convocatoria_base.png` y ejecutad `./deploy.sh build && ./deploy.sh import` (el script incrustará solo la flag invisible y los metadatos).
- [ ] **Reglas:** ajustar los minutos de mentoría en `pages/reglas.md` si aplica.
- [ ] Revisar `docs/checklist-dia-D.md`.

## Notas técnicas

- Todas las flags usan el formato `flag{...}`.
- En CTFd un jugador **no puede desbloquear pistas de pago teniendo 0 puntos**: primero debe puntuar en algún reto inicial.
- El servidor SSH de *Los Aljibes de la Alcazaba* es compartido entre todos los jugadores y está aislado: sistema de ficheros en modo sólo lectura, sin redirección de puertos, con límites de CPU/RAM/procesos y en una red Docker separada de CTFd y la base de datos.
