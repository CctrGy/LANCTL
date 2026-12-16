# Pruebas de aceptación del CLI

El script `tools/test_cli_workflow.py` ejecuta una secuencia ordenada contra el
checkout o un ejecutable LANCTL. Cada ejecución crea un directorio nuevo bajo
`.tool-reports/cli-workflow/`, con datos, preferencias, proyectos, exportaciones
y logs propios. No reutiliza la selección del usuario ni importa datos legacy.
No modifica las variables del shell que lo invoca.

Con LANCTL y sus dependencias instalados en el entorno Python elegido:

```powershell
python tools/test_cli_workflow.py --list
python tools/test_cli_workflow.py --quick
python tools/test_cli_workflow.py
```

`--quick` ejecuta versiones, ayuda raíz y el recorrido funcional. El recorrido
completo añade las rutas canónicas de ayuda obtenidas de los parsers públicos;
no enumera todas las combinaciones posibles de argumentos y alias.

Para probar el programa instalado o compilado:

```powershell
python tools/test_cli_workflow.py --executable "C:\Program Files\LANCTL\LANCTL.exe"
```

## Orden y resultados esperados

1. Versiones y ayudas de los launchers y subcomandos.
2. Inicialización, preferencias CLI e idiomas, con plugins opcionales desactivados.
3. Catálogo y metadatos de plugins locales, sin consultas a GitHub.
4. Creación, selección y verificación de un VLF vacío.
5. Escenario LANLAB de 12 dispositivos activos con semilla fija; listado y exportación.
6. Avance del reloj virtual, verificación de su exportación y parada del simulador.
7. Guardado y nueva verificación del VLF; consulta de coordinación y tareas.

Todos los pasos esperan código `0`. Se comprueba que las exportaciones existan,
que su JSON sea válido, que haya 12 dispositivos y que el reloj avance 120 s.
Un código distinto, timeout, salida truncada o artefacto incorrecto detiene el
recorrido. El script devuelve `1` y conserva `results.json` y stdout/stderr por
paso; devuelve `0` solo al completar el plan. El timeout por comando es 30 s,
ajustable mediante `--timeout`. No oculta los errores redirigiéndolos a éxito.
Ctrl+C conserva el resultado del paso como cancelado y devuelve `130`.

Pasar este recorrido no sustituye a `python -m pytest -q`, las pruebas negativas,
la TUI interactiva ni los protocolos con equipos reales. Solo se ejecuta
descubrimiento sobre el proveedor simulado. No se activan servidores remotos,
servicios del sistema, instalaciones, SSH, WOL ni escaneos de la LAN real.

## GitHub Actions y bloqueo de publicación

CI y Release llaman al mismo workflow reutilizable `cli-acceptance.yml`.
Ejecuta el plan completo sobre el código fuente en Windows y Linux, con
Python 3.10 y 3.11. No utiliza `--quick` ni permite ignorar fallos.

Release espera a ese gate antes de compilar. Después ejecuta el recorrido
contra el binario Windows x64 y los binarios Linux amd64/arm64. Estos pasos
también son obligatorios antes de subir los artefactos de distribución.
El job de publicación exige éxito de preparación, validación, aceptación CLI
y de las dos familias de builds. Un fallo, cancelación u omisión impide que
este workflow publique una release, incluidas las versiones estables.

Los diagnósticos se suben con `if: always()` y se conservan 14 días. Los nombres
de artefactos distinguen sistema, Python o arquitectura. Incluyen `results.json`,
stdout/stderr y los datos sintéticos del recorrido, no datos de producción.
Las subidas de diagnósticos no convierten un job fallido en uno aprobado.

Este bloqueo controla la publicación automática del workflow. Las publicaciones
manuales o desde otras herramientas dependen de los permisos del repositorio.
La dependencia de éxito se establece con
[`jobs.<job_id>.needs`](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-jobs).
