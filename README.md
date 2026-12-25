# Manny Blom — portfolio

Film y Motion son páginas estáticas con animaciones GSAP. Vercel sirve el HTML ya
generado. El catálogo se procesa en tu compu con Python 3, sin dependencias adicionales.

## Mantenimiento

- **Proyectos** en `tools/catalog/film.json` y `tools/catalog/motion.json`.
- **Diseño y textos en español** en `tools/pages/index.html` y `tools/pages/motion.html`.
  Conservá los marcadores entre llaves. Los enlaces de destacados y servicios usan
  `href="{{LINK}}"` y `data-example` con el identificador de una campaña.
- **Traducciones** en `tools/english.py`. Agregá rubros y roles en `TEXT`, tipos de
  trabajo en `KINDS`. Revisá los nombres de campañas en inglés porque se conservan por defecto.
- **Estilos y comportamiento** en `assets/css/site.css` y `assets/js/`.
  `collections.js` agrupa las campañas y `archive.js` controla filtros y visor.

Desde la raíz, después de editar el catálogo, las plantillas o las traducciones, ejecutá

```bash
python3 tools/build.py
python3 tools/build.py --check
```

El primer comando regenera index.html, motion.html y sus dos versiones en en/.
Los cambios manuales en esas cuatro salidas se pierden al regenerar. El segundo
comprueba archivos, portadas, traducciones de rubros y roles, enlaces a proyectos
y coincidencia de las cuatro salidas, sin escribir. Para revisar archivos y peso
ejecutá `python3 tools/media.py`. Busca nombres literales y puede omitir coincidencias
con el mismo nombre o marcar rutas dinámicas. Revisá cada candidato antes de eliminarlo.

## Verlo en tu compu

Ejecutá `npx serve -l tcp://127.0.0.1:4173` desde la raíz si el servidor está apagado.
Abrí [Film](http://127.0.0.1:4173/) o [Motion](http://127.0.0.1:4173/motion).
Probá también /en y /en/motion. El navegador elige el idioma inicial y el selector
guarda tu preferencia. Los enlaces directos a proyectos conservan el idioma de la URL.

## Agregar una campaña o un cliente

1. Elegí un identificador único en minúsculas con guiones y creá la carpeta correspondiente
   dentro de `assets/archivo/`. Guardá ahí los archivos web. Conservá los originales aparte.
2. Agregá una entrada al catálogo correspondiente, separada de la anterior con una coma.
   Este ejemplo de Film usa la carpeta `assets/archivo/marca-verano-2027/`.

```json
"marca-verano-2027": {
  "title": "Marca",
  "kind": "Fashion film · Verano",
  "year": 2027,
  "category": "Moda",
  "href": "",
  "items": [
    {"src": "01.webp", "w": 720, "h": 1280, "video": "01.mp4"},
    {"src": "02.webp", "w": 1280, "h": 720}
  ]
}
```

3. Repetí exactamente `title` para agrupar al mismo cliente dentro de una disciplina.
   Un nombre nuevo crea una marca. El año más reciente aparece primero. Dentro del
   mismo año se respeta el orden de carga del catálogo. En Motion omití `category`.
   Usá una URL https en `href` o dejalo vacío para abrir la primera pieza sin JavaScript.
4. El orden de `items` define el visor. Indicá las dimensiones reales del WebP.
   Para una foto omití `video`. Para clips, la herramienta usa MP4 H.264 sin audio,
   unos 4 segundos, 30 fps, yuv420p y faststart. Ver [preparación por lotes](tools/archivo/README.md).
5. La tarjeta usa la primera pieza. Para cambiarla podés indicar `poster` y `preview`
   con rutas desde la raíz como `assets/films/ejemplo.mp4` para el video.
   La marca toma el trabajo más reciente salvo que una campaña tenga `"cover": "02.webp"`.
   Elegí una sola portada por marca. Con `priority` numérico junto a la portada, los
   valores menores aparecen antes dentro del mismo año. Los totales se recalculan solos.
6. Regenerá y revisá la grilla, el visor y los filtros en ambos idiomas.

### Compartir y recorrer proyectos

El botón de enlace del visor copia una dirección como `/#proyecto/hielo-y-aventura`
o `/motion#proyecto/mobbex-2026`. Conservá los identificadores de trabajos ya compartidos.
Para mostrar un crédito confirmado, agregá el campo opcional `"role": "Filmación y edición"`
al proyecto en el catálogo. Si se omite, el visor no muestra ningún rol.

Las flechas izquierda y derecha recorren las piezas. Inicio y Fin llevan a los extremos.
Escape o Atrás cierran el visor al abrirlo desde la grilla. Al abrir un enlace directo,
usá Cerrar o Escape para ir al Archivo. La pausa se conserva entre proyectos de la misma
página. Con movimiento reducido, elegí Reproducir videos para iniciar los clips.

### Datos de contacto

Están en la sección Contacto, al final de ambas plantillas (`<ul class="contact">`), una fila por canal.
Cada fila tiene el texto que se ve y su enlace:

- **Mail:** `mailto:tu@mail.com?subject=…` y, en el botón de copiar, `data-copy="tu@mail.com"`.
- **WhatsApp:** `https://wa.me/5493517739150?text=…` — el número va sin `+` ni espacios; lo que
  sigue a `text=` es el mensaje que aparece escrito cuando alguien abre el chat.
- **Instagram:** el enlace al perfil.

Los botones "Escribime" del menú y del inicio llevan a esta sección. Si cambiás el mail o el
teléfono, actualizalos también en el bloque `application/ld+json` del `<head>`.

### Video de la home

Entre el inicio y el Archivo hay un video horizontal de borde a borde. Para cambiarlo, reemplazá
`assets/video/showreel.mp4` y `assets/video/showreel-poster.jpg` (la imagen que se ve mientras carga),
o cambiá `src` y `poster` en la sección `showreel` de `tools/pages/index.html`. Conviene H.264, sin audio y de menos
de 8 MB. Conservá `preload="none"` y los controles nativos para la navegación sin JavaScript.
Con JavaScript el video se reproduce al entrar en pantalla y se pausa al salir. Con movimiento
reducido espera a que el visitante elija Reproducir. Al reemplazar el material, usá nombres
nuevos para el video y el póster para evitar que se muestre una versión anterior en caché.

La página de Motion tiene su propia sección igual, entre el inicio y el Archivo, pensada para un
reel de motion. Hoy usa el mismo video de prueba: para cambiarlo, subí el reel (por ejemplo
`assets/video/reel-motion.mp4` y su póster) y cambiá `src` y `poster` en la sección `showreel` de
`tools/pages/motion.html`.

### El título del inicio

El título llena el ancho de la página porque sus medidas están calculadas para ese texto
(`--fit0`, `--p10`, `--p20` y sus pares `…span` en `.hero__title`, dentro de `site.css`).
Si cambia el texto del título hay que volver a medir esos números.

## Antes de publicar

1. Corré `python3 tools/build.py --check` y `git diff --check`.
2. En escritorio y celular, comprobá las vistas por marca y año, búsqueda, portadas,
   siguiente pieza, Escape, enlaces compartidos, teclado, movimiento reducido y contacto.
3. Revisá `git status`. Incluí fuentes, archivos multimedia y las cuatro páginas
   generadas en el cambio aprobado. Las herramientas quedan fuera del sitio por .vercelignore.
4. El push a la rama de producción activa Vercel. Una vez autorizado y publicado,
   verificá las cuatro rutas en producción y los enlaces compartidos de campañas anteriores.

## Créditos

- Animación: [GSAP](https://gsap.com) 3.15.1 con ScrollTrigger, SplitText y Observer, bajo su
  [licencia estándar sin costo](https://gsap.com/standard-license).
- Tipografía: [Archivo](https://github.com/Omnibus-Type/Archivo), de Omnibus-Type, bajo SIL Open
  Font License 1.1 (`assets/fonts/OFL.txt`).

## SEO y medición

El sitemap contiene las cuatro páginas canónicas con sus alternativas de idioma. Al cambiar
de dominio actualizá también robots.txt, sitemap.xml, los datos estructurados, el generador
en tools/english.py y el dominio permitido en assets/js/metrics.js. Tras publicar, verificá
la propiedad en Search Console y registrá https://mannyblom.vercel.app/sitemap.xml.
Los proyectos del visor usan fragmentos y comparten la página del Archivo.

La configuración en assets/js/metrics.js sólo carga scripts en mannyblom.vercel.app.
Con Global Privacy Control o Do Not Track activos se omite la medición. Se eliminan
los parámetros y fragmentos de la URL del evento antes del envío.

- Speed Insights queda preparado para producción. Verificá la recepción de métricas en el panel.
- Web Analytics queda apagado. Antes de cambiar analytics a true, habilitá el servicio en
  Vercel y comprobá la ruta del script en el despliegue.
- Activá events sólo si el plan admite eventos personalizados. Los eventos distinguen
  disciplina e idioma y registran clics en proyectos, compartir, contacto y sus canales.
  Un clic indica intención. No permite saber si se envió un correo o mensaje de WhatsApp.
  No se pasan mensajes, teléfonos, correos ni búsquedas al registro de eventos.

Ver el [informe de Lighthouse](tools/auditoria-2026-12-24.md).
