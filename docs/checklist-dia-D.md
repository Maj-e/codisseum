# Checklist día D

## La víspera
- [ ] `PUBLIC_HOST` correcto en `.env` → `./deploy.sh up`
- [ ] Hacer **todo** el CTF con una cuenta de prueba (y borrarla después en Admin → Users / Teams)
- [ ] Comprobar desde otra máquina: `ssh iniciado@HOST -p 2222`
- [ ] Enviar el mensaje de Slack (`docs/invitacion-slack.md`)
- [ ] `./deploy.sh backup`

## El mismo día
- [ ] Generar el enlace/QR de invitación **el mismo día** (si no, da error al elegir equipo):
      `./deploy.sh qr http://HOST:8000/register` (o el enlace de invitación de equipo de CTFd)
- [ ] Probar el QR con un móvil y comprobar que se entra en la liga
- [ ] Admin → Config → Start/End time
- [ ] Recordar a los jugadores: formato `flag{...}`, leerlo todo, la página `/reglas`

## Después
- [ ] `./deploy.sh backup` (marcador final)
- [ ] Commit + push del repo a GitHub para no volver a perderlo
