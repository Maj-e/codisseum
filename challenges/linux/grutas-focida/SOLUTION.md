# Las Grutas de la Fócida — solución

```
ssh iniciado@HOST -p 2222        # contraseña: delfos (configurable en .env)
find ~/grutas/ -type f -size 42c -user sacerdotisa
cat <ruta>
```

Sólo `-size 42c` no basta (hay vasijas de 42 bytes de otros dueños) y sólo `-user` tampoco
(la sacerdotisa tiene más vasijas). El laberinto lo genera `services/grutas/generar_grutas.py`
al construir la imagen (semilla fija → misma ruta siempre).

Flag: `flag{f1nd_th3_pyth1an_v4p0rs}`
