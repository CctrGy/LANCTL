# Idiomas de LANCTL

LANCTL utiliza catálogos JSON con extensión `.lang`. Las claves son contratos
estables, por ejemplo `LANCTL.CORE.APP.CANCELLED`, y no el texto original.

```json
{
  "schemaVersion": 2,
  "meta": {"code":"es","name":"Spanish","nativeName":"Español","region":"España","version":"2.0","author":"LANCTL"},
  "SHARED": {
    "LANCTL.CORE.APP.CANCELLED": "Operación cancelada.",
    "LANCTL.LANGUAGE.ERROR.NOT_FOUND": "Idioma no instalado: {language}"
  },
  "LAUNCHERS": {
  }
}
```

Los placeholders deben coincidir con el catálogo inglés. Una instalación nueva
genera únicamente `english.lang`; otros idiomas se instalan aparte.

```text
./data/lc/config/languages/
├── english.lang
├── español.lang
└── languajes.json
```

La ruta histórica `data/lc/languajes` se resuelve a `config/languages`.
Se conserva el nombre histórico del registro `languajes.json`; es un índice
generado por LANCTL y no debe editarse manualmente.

```bat
lanctl language list
lanctl language use es
lanctl language info es
lanctl language validate español.lang
lanctl language install español.lang
lanctl language export plantilla.lang
```

Las claves ausentes siempre usan inglés como fallback. Un LCP puede aportar un
catálogo declarando una extensión `language` cuyo `specification.file` apunte a
su `.lang`; requiere el permiso `language.register`.

Los módulos nuevos deben usar `t("CLAVE")` para todo texto visible.

## Catálogos oficiales incluidos en el instalador

`bundled/languages/` contiene los catálogos de distribución, distintos del
directorio mutable del usuario. `catalog.json` y
`packaging/inno/program-languages.iss` se generan con:

```sh
python tools/generate_installer_languages.py
python tools/generate_installer_languages.py --check
```

Para incorporar un idioma, añade su `.lang` con metadatos, código único y
placeholders compatibles y vuelve a generar esos dos archivos. No hace falta
editar una enumeración de idiomas en el asistente. La validación rechaza
catálogos incompatibles, códigos duplicados, enlaces y nombres no válidos.
El manifiesto asocia cada catálogo a su SHA-256; el servicio vuelve a comprobarlo
antes de instalar o seleccionar un idioma. El bundle siempre incluye inglés.

Setup usa `setup-defaults --language CODIGO` para el primer inicio. Durante
una actualización conserva la configuración salvo `--change-language`
explícito. Un catálogo personalizado ya instalado y válido se conserva. El
gestor de idiomas del primer arranque lee el mismo directorio e índice que
la instalación; el código no puede quedar seleccionado sin catálogo válido.

El asistente tiene traducciones propias en `packaging/inno/messages.iss`, con
las mismas claves para inglés y español. Sus mensajes estándar se obtienen de
los `.isl` oficiales de Inno Setup. Añadir otro idioma del asistente requiere
su entrada `[Languages]` y sus traducciones de mensajes personalizados; es
independiente de añadir un catálogo de idioma del programa.

## Contrato v2 y transición


Los mapas `P100-STRING-MAP.lang` son inventarios con idioma nulo, no catálogos
instalables. Los IDs provisionales `P100.STRING.*` no deben usarse en producción.

La fuente bilingüe conserva las claves históricas en `shared/i18n.py` y las
cadenas de presentación nuevas en `shared/ui_messages.py`. Los archivos de
salida son reproducibles; no editar los catálogos oficiales generados a mano:

```sh
python tools/generate_language_catalogs.py
python tools/generate_installer_languages.py
python tools/generate_language_catalogs.py --check
python tools/generate_installer_languages.py --check
python tools/audit_language_usage.py
```


## Consumidores y parámetros

Python utiliza `t("CLAVE", nombre=valor)` en el punto de presentación. Los
textos definidos como datos estáticos almacenan claves y se resuelven al
renderizar, no al importar el módulo. `language_context("en")` permite generar
referencias canónicas sin escribir preferencias ni alterar el idioma de otras
tareas. La selección CLI persiste en la configuración; reiniciar aplica el
idioma a CLI/TUI. Los catálogos v2 distribuyen las claves entre `SHARED` y las
secciones activas de `LAUNCHERS`: `CLI`, `TUI` y `SHARED`. Las preferencias de
interfaces retiradas no forman parte del contrato actual.

Los placeholders son nombres simples `{device}`, `{path}`: ni atributos,
índices ni campos de formato anidados. Mantener el mismo conjunto en ambos
idiomas. Los valores interpolados y los datos del inventario no se traducen.
Las traducciones nunca se evalúan como código.

## Informes locales de auditoría

Los inventarios y mapas de trabajo se generan en `.tool-reports/languages/`,
fuera de la documentación versionada. Se pueden reproducir cuando se necesiten:

```sh
python tools/generate_string_inventory.py
python tools/audit_language_usage.py
python tools/generate_string_map.py
python tools/generate_string_inventory.py --check
python tools/audit_language_usage.py --check
python tools/generate_string_map.py --check
```

El inventario incluye archivo, posición, contexto, propietario y huella de las
fuentes. Los recuentos contienen repeticiones y datos técnicos; no equivalen a
mensajes pendientes de traducir. La auditoría comprueba claves y placeholders,
pero la cobertura de textos dinámicos necesita revisión funcional.

El mapa protege las asignaciones manuales frente a sobrescrituras. Si cambia
el inventario después de anotar el mapa, hay que reconciliar esas decisiones;
no borrar el mapa para forzar su regeneración. `.tool-reports/` está ignorado por
Git: las anotaciones importantes deben conservarse explícitamente antes de
limpiar informes locales. Los mapas no sustituyen a los catálogos oficiales.

## Presentación y diagnóstico

Las parejas fuente se mantienen en `src/lanctl/shared/ui_messages.py` y se
cargan de forma diferida. `generate_language_catalogs.py` genera los catálogos
oficiales; `generate_installer_languages.py` actualiza hashes.
`audit_language_usage.py` contrasta referencias, parámetros y candidatos residuales.

`TranslatedText` conserva el texto canónico para el logger y la etiqueta original
para identificadores de navegación. Los adaptadores de metadatos traducen al
presentar, sin cambiar claves, datos ni valores persistidos. Los errores técnicos
y salida externa se conservan. Los plugins externos deben declarar sus propios
textos/claves: no se traducen datos arbitrarios por coincidencia de palabras.
