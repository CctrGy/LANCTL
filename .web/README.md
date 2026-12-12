# Fuentes públicas de LANCTL

Esta carpeta prepara la presentación de LANCTL en Victor.dev. No contiene
plantillas del sitio ni publica páginas. El importador de este contrato en
`CctrGy/cctrgy.github.io` sigue pendiente; hasta entonces se conserva la
publicación manual y no se retiran los HTML existentes, incluido `info.html`
en la raíz de LANCTL. La referencia de comandos conserva su generador propio.

## Contrato y edición

`publication.json` es la fuente de nombre, resumen, enlaces, madurez y entrega
seleccionada. `publication.schema.json` define el contrato v1 con campos
obligatorios, límites y rechazo de campos desconocidos en todos los objetos.
Las versiones desconocidas se rechazan. `license: null` significa que no hay
licencia explícita. `selected_release: null` significa que no se ha seleccionado
una entrega; no afirma que GitHub carezca de publicaciones.

La identidad `6f8c36e9-29e6-45fe-9997-a19988e56167` se conserva del manifiesto
local anterior `.project/project.json` de ProjectDock. No se publica ese archivo
porque contiene configuración local. No existe todavía
`.project/projectbench.json`; si se crea debe conservar este ID. El comprobador
rechaza una discrepancia con ese futuro manifiesto.

`content/es/` contiene resúmenes públicos propios, no copias extensas de `docs/`.
Se declara solo español; al importar, un idioma no disponible debe mostrar el
contenido español e identificarlo como tal. Los textos generales y títulos del
sitio siguen en `languajes/` y `theme/scripts.js` del repositorio web hasta que
se adapte su lector; no hay traducciones nuevas vacías ni claves duplicadas.

`assets/icon.png` es una copia seleccionada de `assets/lanctl-icon.png` del
proyecto. No se han seleccionado capturas. Cada captura futura necesita `alt`.
Las rutas se resuelven desde `.web/` y deben permanecer dentro de ella incluso
al resolver enlaces simbólicos. No se incorporan datos, registros ni secretos.
La salida eventual `build/web/` ya está excluida por la regla `build/`.

## Rutas existentes y futura importación

Se conserva el slug exacto `lanctl` y el prefijo `https://cctrgy.github.io/lanctl/`.

| Fuente | Destino existente |
| --- | --- |
| `content/es/overview.md` y resumen | `/lanctl/index.html` |
| `content/es/specs.md` | `/lanctl/specs.html` |
| Manifiesto e instalación | `/lanctl/info.html` |
| Entrega seleccionada e instalación | `/lanctl/download.html` |
| Nombre, resumen, icono, tecnologías | `/projects.html` |
| Canales | `/contact.html` |
| Generador actual de Reference | `/lanctl/reference/` |

El inventario del sitio se contrastó el 9 de diciembre de 2026 con su commit
`4d9b3702602b78261e7910116e0d57e0e0008eda`. La ficha y las descargas aún
contienen textos de 0.3.1-beta.2/v0.3.1-beta.1 y una descripción anterior de
la GUI. Estas fuentes describen v0.3.3, contrastada ese día mediante la API de
GitHub Releases; sus seis paquetes y hashes son enlaces reales publicados.
La comprobación local valida el contrato, no vuelve a consultar la red.

El importador futuro debe conservar esas URLs, transformar los enlaces Markdown,
copiar los recursos seleccionados y respetar `<base href="../">`. Debe utilizar
el diseño y navegación compartidos, indicar la sección actual, presentar la
licencia no definida y distinguir la madurez de la entrega. Con entrega nula
no debe generar un botón de descarga. Un fallo de consulta remota debe conservar
la última información verificada y mostrar su estado, sin inventar ausencia.

El sitio decide portada y Feria; `placement` solo solicita una ubicación.
El importador registrará repositorio, commit e identidad fuera de estas fuentes,
mantendrá un inventario de salidas y generará una previsualización revisable.
No debe sustituir archivos manuales ni desplegar automáticamente al modificar
este repositorio. La adaptación y revisión visual se realizan en el repositorio
web antes de publicar; crear `.web/` no completa esa integración.

## Comprobación

Instala las dependencias de desarrollo y ejecuta:

```sh
python -m pip install -e ".[dev]"
python tools/check_web_publication.py
```

CI ejecuta la misma validación. Comprueba esquema, idioma de respaldo,
existencia y confinamiento de recursos e identidad de ProjectBench si existe.
Actualizar una release es una selección editorial explícita: conserva su tag
original, indicador preliminar, URLs de archivos reales y referencia a hashes.
No modifica ramas `stable/*`, tags ni instaladores publicados.
