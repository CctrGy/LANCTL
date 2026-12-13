# Plantilla de plugin LANCTL

Copia este directorio a un repositorio llamado `LANCTL.plugin-example.hello`.
Personaliza `plugin/plugin.info`, el código y los identificadores de `api/api.map`.
Si cambias el nombre del repositorio, cambia también el ID del manifiesto:
`LANCTL.plugin-categoria.nombre` corresponde a `lanctl.categoria.nombre`.

```text
plugin/          Contenido que LANCTL convierte a .lcp
  plugin.info    Identidad, versión, autor, compatibilidad y permisos
  main.exec      Entrada del plugin
  api/api.map    Extensiones declarativas del ejemplo
tests/           Pruebas del autor, fuera del paquete
tools/           Herramientas locales, fuera del paquete
dist/            Paquetes generados, ignorados por Git
README.md        Documentación del repositorio
```

Puedes añadir `plugin/assets/`, `plugin/config/` y `plugin/lib/`. Incluye tu
licencia en `plugin/LICENSE`. LANCTL no incluye claves, archivos ocultos, cachés,
pruebas ni herramientas del repositorio en el paquete.

Con LANCTL instalado en el entorno de desarrollo:

```powershell
python -m pytest tests
python tools/build.py
lanctl -plugin install dist/lanctl.example.hello-1.0.0.lcp
```

Una vez publicado tu repositorio:

```powershell
lanctl -plugin install https://github.com/TU_USUARIO/LANCTL.plugin-example.hello
lanctl -plugin install https://github.com/TU_USUARIO/LANCTL.plugin-example.hello --ref v1.0.0
```

La instalación desde código genera un LCP sin firma y lo deja desactivado. No
ejecuta `tools/build.py`. Para distribuir un plugin trusted, publica un `.lcp`
firmado como asset de una release y usa `lanctl -plugins import URL`.

Para crear un paquete firmado localmente:

```powershell
python tools/build.py --signing-key RUTA_EXTERNA_A_LA_CLAVE.pem
```

Las dependencias son otros plugins ya instalados, declarados en `depends`.
La instalación no ejecuta pip ni descarga dependencias de Python.
