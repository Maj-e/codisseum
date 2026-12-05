# El Censo Infinito del Puerto — solución

```
grep -o "flag{[^}]*}" censo_portuario.txt
```

(Hay palabras trampa en latín como *flagellum* / *flagrans*: conviene buscar `flag{` y no sólo `flag`.)

Flag: `flag{gr3p_3l_c3ns0_d3_m4l4c4}`
