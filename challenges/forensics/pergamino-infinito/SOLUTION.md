# El Pergamino Infinito de las Musas — solución

```
grep -o "flag{[^}]*}" pergamino.txt
```

(Hay palabras trampa como *flagellum* / *flagrans*: buscar `flag{` y no sólo `flag`.)

Flag: `flag{gr3p_th3_muf4s_s0ng}`
