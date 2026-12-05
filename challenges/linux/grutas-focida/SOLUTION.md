# Los Aljibes de la Alcazaba — solución

```
ssh operador@HOST -p 2222        # contraseña: malaka (configurable en .env)
find ~/aljibes/ -type f -size 53c -user alcaide
cat <ruta>
```

Sólo `-size 53c` no basta (hay ánforas de 53 bytes de otros custodios) y sólo `-user alcaide` tampoco
(el alcaide tiene más ánforas con otros tamaños). El laberinto lo genera `services/grutas/generar_grutas.py`
al construir la imagen (semilla fija → misma ruta siempre).

Flag: `flag{4lj1b3s_d3_m4l4k4_ssh}`
