# Auditoría local del 24 de diciembre de 2026

Se usó Lighthouse 13.9.1 con Chromium, una ejecución por página y perfil. El servidor local
sirvió los archivos sin compresión ni caché. Incluye la sección de marcas pendiente de publicación.
Los resultados pueden variar entre ejecuciones. La comparación inicial se hizo en móvil en español.

| Página y perfil | Rendimiento | Accesibilidad | LCP | CLS | TBT | Transferencia |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Film ES móvil antes | 79 | 97 | 4,9 s | 0,001 | 20 ms | 1689 KiB |
| Film ES móvil después | 85 | 100 | 4,3 s | 0,001 | 10 ms | 541 KiB |
| Motion ES móvil antes | 80 | 97 | 4,9 s | 0,001 | 0 ms | 1268 KiB |
| Motion ES móvil después | 83 | 100 | 4,4 s | 0,001 | 0 ms | 542 KiB |
| Film EN móvil | 82 | 100 | 4,4 s | 0,001 | 0 ms | 540 KiB |
| Motion EN móvil | 83 | 100 | 4,4 s | 0,001 | 0 ms | 542 KiB |
| Film ES escritorio | 100 | 100 | 0,7 s | 0,026 | 0 ms | 541 KiB |
| Motion ES escritorio | 100 | 100 | 0,7 s | 0,025 | 0 ms | 542 KiB |

SEO y buenas prácticas obtuvieron 100 en todas las ejecuciones. El LCP móvil todavía supera
el objetivo de 2,5 s. Lighthouse identificó el texto de presentación del hero en la prueba
inicial. Comparar la aparición del texto en producción con el inicio de GSAP y la descarga de
la fuente antes de modificar la animación. La reducción de transferencia viene principalmente
de postergar las miniaturas alejadas de la pantalla.

## Repetir

Usar un servidor estático con las rutas limpias de Vercel. Con Lighthouse 13.9.1 y Chrome
disponibles, ejecutar desde una carpeta temporal. Variar la URL entre /?lang=es,
/motion?lang=es, /en y /en/motion. Agregar --preset=desktop para escritorio.

```sh
lighthouse 'http://127.0.0.1:4173/?lang=es' --chrome-flags='--headless --disable-gpu --lang=es-AR' --extra-headers='{"Accept-Language":"es-AR,es;q=0.9"}' --only-categories=performance,accessibility,best-practices,seo --output=json --output-path=./film.json
```

Para tomar decisiones sobre producción, repetir cada escenario varias veces y comparar medianas.
Medir LCP, CLS e INP de visitas reales por dispositivo cuando alcance el volumen de datos.
TBT mide bloqueo en laboratorio y no sustituye INP.
