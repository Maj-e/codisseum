# Checklist día D — secur0 CTF

## La víspera
- [ ] `PUBLIC_HOST` correcto en `.env` → `./deploy.sh up`
- [ ] Hacer **todo** el CTF con una cuenta/equipo de prueba en incógnito (y borrarlos después en Admin → Users / Teams)
- [ ] Comprobar desde otra máquina: `ssh operador@HOST -p 2222` (contraseña: `malaka` o la definida en `.env`)
- [ ] Publicar el mensaje de convocatoria en los canales de **secur0 Málaga** (`docs/invitacion-slack.md`)
- [ ] `./deploy.sh backup`

## El mismo día
- [ ] Generar el código QR de registro:
      `./deploy.sh qr http://HOST:8000/register` → `out/qr-registro.png`
- [ ] Probar el QR con un móvil conectado a la red del evento y comprobar que abre el registro
- [ ] Admin → Config → Start/End time (si queréis apertura/cierre automático del marcador)
- [ ] Recordar a los asistentes: formato `flag{...}`, leer bien la historia y revisar `/reglas`

## Después
- [ ] `./deploy.sh backup` (marcador final de recuerdo)
- [ ] Commit + push de cualquier ajuste de última hora al repositorio
