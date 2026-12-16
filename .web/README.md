# Fuentes públicas de LANCTL

Esta carpeta prepara la presentación de LANCTL en Victor.dev. No contiene
plantillas del sitio ni publica páginas. El importador de este contrato en
`CctrGy/cctrgy.github.io` sigue pendiente; hasta entonces se conserva la
generación en el repositorio web independiente. Las páginas antiguas se
conservan únicamente cuando lo requiere la compatibilidad de enlaces. La
referencia de comandos mantiene su generador propio en LANCTL.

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
| `content/es/overview.md` y resumen | `/lanctl/` |
| `content/es/specs.md` | `/lanctl/specs` |
| Manifiesto y requisitos | `/lanctl/specs` |
| Entrega seleccionada e instalación | `/lanctl/download` |
| Catálogo oficial del repositorio web | `/lanctl/plugins.html` |
| Nombre, resumen, icono, tecnologías | `/projects.html` |
| Canales | `/contact.html` |
| Generador actual de Reference | `/lanctl/reference` |

El sitio utiliza cinco páginas de proyecto al mismo nivel: `index.html`,
`download.html`, `reference.html`, `specs.html` y `plugins.html`. Los enlaces
públicos de la tabla son sus destinos canónicos. `info.html` y el directorio
histórico `reference/` no son nuevos destinos de publicación; su recuperación
se mantiene en el repositorio web para conservar enlaces anteriores.

Las fuentes describen la suite CLI/TUI y seleccionan la entrega estable v0.3.5,
publicada el 13 de diciembre de 2026 y contrastada con GitHub Releases el
16 de diciembre de 2026. La versión de desarrollo del checkout se indica por
separado en el README del proyecto. La comprobación local valida el contrato;
no vuelve a consultar la red.

La presentación vigente se genera en el repositorio web mediante
`tools/build_lanctl.py`: Overview, Download, Reference, Specs y Plugins. El
catálogo de plugins se sincroniza desde sus manifiestos mediante
`tools/sync_lanctl_plugins.py`. El workflow del repositorio web regenera y
publica el sitio; no importa automáticamente esta carpeta `.web/`.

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
