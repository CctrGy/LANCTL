# Verificación de la integración LanEcho — 2026-12-12

## Ampliación de identidad local — LanEcho 0.2.0

Se añadieron `-name`, `-alias` y `-description`, con sus equivalentes de doble
guion. Guardan un perfil del usuario y terminan; `--show-config` lo consulta y
`--serve` permite guardar y responder en una sola orden. Un agente abierto recoge
los cambios del mismo perfil sin reinicio. El perfil tiene esquema 1, escritura
atómica y bloqueo entre procesos. La corrupción conserva el archivo; durante la
ejecución conserva también la última identidad válida y emite un diagnóstico.

La respuesta `lanecho/1` incorpora `description` como campo opcional validado
hasta 512 caracteres imprimibles. Los agentes 0.1.0 siguen siendo compatibles.
LANCTL muestra ese texto como declaración pública en la consulta Echo y en el
informe profundo, sin sobrescribir los datos administrados en el inventario.

Comprobaciones de esta ampliación:

- **10 pruebas LanEcho aprobadas** con el código fuente y con el ejecutable
  Windows recompilado. Incluyen persistencia, actualizaciones concurrentes,
  fallo de sustitución, perfiles dañados o de otra versión, recarga en ejecución,
  rechazo de escrituras de red y respuesta Unicode de tamaño acotado.
- **68 pruebas LANCTL aprobadas, 4 subtests**, entre Echo, escaneo individual y
  escaneo profundo. Se verifica compatibilidad sin descripción, rechazo de datos
  inválidos y conservación de nombre, alias, descripción, CNF y grupos centrales.
- Recorrido real con `LanEcho.exe 0.2.0` y el cliente LANCTL, perfiles temporales
  y UDP localhost: configuración desde CLI, recepción de descripción, cambio
  durante la ejecución y conservación de la identidad central. Procesos cerrados
  al terminar. El JSON del ejecutable se emite en UTF-8 también al redirigirlo.
- Ruff y formato de los archivos afectados: correctos. `compileall` de LanEcho:
  correcto. No se repitió la suite general bloqueada de la integración inicial;
  sus limitaciones se conservan más abajo.

Se compiló únicamente `LANECHO/dist/LanEcho.exe`. Los instaladores LANCTL/LANIP
no se recompilaron. La nueva persistencia Linux está implementada, pero todavía
no ejecutada en Linux; los permisos POSIX requieren verificación en esa plataforma.

## Cambio


## Comprobaciones realizadas

- Windows, Python 3.11: batería relacionada de CLI, TUI, escaneo, configuración,
  interfaces, proyectos aislados, idiomas y completado: **413 passed, 6 skipped,
  30 subtests passed**. Los seis omitidos pertenecen a comprobaciones opcionales.
- Prueba independiente de navegador con Edge headless: **1 passed**. Comprueba
  que el filtro Echo conserva equipos históricos desconectados, excluye equipos
  sin evidencia, permite volver al listado completo y traduce la etiqueta en
  inglés y español. Captura visual inspeccionada: el selector y la fila caben
  correctamente a 1440 × 900.
- Prueba real contra `LanEcho.exe` 0.1.0, arrancado en localhost con puerto
  temporal: `scan -echo --target 127.0.0.1 --json` recibió nombre, alias, versión
  y sistema operativo, y persistió `ECHO` en un inventario temporal. El proceso
  y su hijo onefile se cerraron al finalizar.
- Pruebas UDP: correlación por nonce, filtro por alias, rechazo de mensajes
  inválidos y controles de terminal, origen fuera de alcance, límites, broadcast
  asociado a interfaz, equipo descubierto únicamente mediante Echo, conservación
  de identidad e historial, bloqueo de laboratorio y veto de plugins.
- Fallos: diagnóstico Echo propio sin perder resultados L3 y propagación de
  cancelación. El informe profundo conserva las incidencias de la fase.
- Ruff sobre todos los módulos modificados: correcto. Formato global: correcto.
- `compileall` de fuentes y pruebas: correcto.
- Bandit en los dos módulos nuevos: sin hallazgos de nivel medio/alto. El socket
  UDP de respuestas usa un puerto efímero y se cierra al terminar; su escucha
  temporal en dirección comodín está documentada mediante una exclusión B104
  específica, sin exponer un servicio persistente.
- Recursos bilingües, manifiesto del instalador, referencias CLI/web y catálogo
  de errores regenerados desde sus fuentes. Auditoría de idioma regenerada.

Comando de batería relacionada:

```text
```


## Verificaciones generales pendientes o con fallos

- La suite general `python -m pytest -q --tb=short` presentó fallos y dejó de
  avanzar alrededor del 86 %, con un proceso hijo de multiprocessing sin
  progreso durante varios minutos. Se interrumpió y se verificó que sus procesos
  propios terminaron. No se declara aprobada la suite completa.
- El recorrido antiguo `tests/test_desktop_browser.py`, habilitado expresamente,
  falla más adelante esperando el literal «Cambios guardados.». La prueba nueva
  de filtro Echo se ejecutó por separado y pasó; no se modificó el recorrido
  antiguo para ocultar ese fallo.
- Ruff global conserva un hallazgo SIM102 ajeno a esta integración en
  `src/lanctl/core/plugins/isolated_runtime.py`. No se modificó ese componente.
- No se ha ejecutado Linux ni una prueba física entre dos equipos o entre VLAN.
  Broadcast real, reglas de firewall y distribución multiplaforma siguen
  pendientes de verificación en esos entornos.

## Contratos, datos y distribución

Se reutilizan `discoveryMethods`, `lastDiscovery` y `lastSeen`; no hay otro almacén
ni migración destructiva. Las claves de configuración y los campos del informe
son aditivos. El respondedor permanece en su repositorio independiente, sin
dependencia de importación desde LANCTL. No se instalan agentes remotamente.

Trabajo en `codex/lanecho-integration`. Se preservó la reorganización y los cambios
locales que ya existían. No se prepararon commits ni publicaciones y no se
recompilaron los instaladores o ejecutables de LANCTL/LANIP.
