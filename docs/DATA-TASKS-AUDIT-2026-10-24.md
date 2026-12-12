# Auditoría de datos y tareas — 24/10/2026

## Alcance y conclusión

Revisión transversal de las rutas de entrada, persistencia, ejecución, cierre y
coordinación de LANCTL, LANIP, LANWIRE, LANRACK, LANMON, LANACCESS y plugins.
Base examinada: `9f0722c8f15c03cd55e80ac5d6809b94b3db6bf0`, procedente de
`experimental-gui`, versión `0.3.4-alpha.1`. El árbol estaba limpio al empezar.
La documentación de esta revisión se prepara en `codex/data-tasks-audit`.

**Se identifican 12 hallazgos: 1 Crítico, 7 de gravedad Alta y 4 de gravedad Media.**
Hay 15 observaciones reproducidas con datos temporales, fallos inyectados y
barreras de concurrencia. Esto no demuestra ausencia de otros fallos ni certifica
una versión estable. El hallazgo crítico DT-12 se confirmó al cerrar la revisión.

El usuario aclara que el objetivo principal era evaluar la viabilidad de migrar
LANCTL a otro lenguaje y solicita conservar estos hallazgos como pendientes.
La evaluación de migración se desarrolla en
[LANGUAGE-MIGRATION-ASSESSMENT-2026-10-24.md](LANGUAGE-MIGRATION-ASSESSMENT-2026-10-24.md).

El problema principal es la desigualdad entre subsistemas: existen transacciones
y recuperación duradera en algunas rutas, mientras otras tratan varios archivos,
una sesión y su proceso, o un proyecto y sus muestras como operaciones separadas.
Un reemplazo atómico de un archivo no hace atómica una operación de varios archivos.
Tampoco registrar una tarea o devolver un PID demuestra que haya empezado o terminado.

Esta entrega contiene diagnóstico, reproducciones y prioridades; las correcciones
de producción quedan pendientes. No se modifican fuentes, tests existentes,
contratos públicos, permisos, datos del usuario ni recursos visuales de GUI-DESIGN.
Los adaptadores GUI se examinan únicamente por sus contratos y flujo de datos.

## Mapa de datos y responsabilidades

| Área | Entrada y transformaciones | Persistencia y propietario | Observación |
| --- | --- | --- | --- |
| Configuración | CLI, formularios, catálogos → política de interfaz/launcher → documento canónico y vista compatible | `config.py`, `settings_policy.py`, `apps/suite/settings.py` | La validación común y `update_config` están presentes. La vista plana, documento y baselines exigen mantener una única ruta de modificación. |
| Inventario IP y grupos | Escáner, edición y dispositivos de plugins → normalización e identificación → cambios de dispositivos/grupos | `database.py`, `group_database.py`; JSON del workspace | Existe journal para el par devices/groups y comprobación de revisiones. El Core depende de modelos de la aplicación IP: acoplamiento a conservar mediante adaptadores antes de una futura extracción. |
| Inventario físico | LANWIRE/LANRACK → validación de colocación, dimensiones y revisión → IDF | `apps/wire/idf/database.py`, `physical_mutations.py`; archivo físico por workspace | Los cambios físicos se vinculan al proyecto de origen; el fallo al guardar VLF distingue cambios ya confirmados. La base histórica sigue aparte. |
| Proyectos | VLF → validación de hashes/SQLite → materialización; workspace → VLF → comprobación posterior | `projects/workspace.py`, `vlf.py`, `save_policy.py` | La materialización de varios archivos no tiene recuperación equivalente al journal de grupos. Véase DT-02. |
| Coordinación | Sesiones, escrituras, comandos de refresco → eventos y tareas correlacionadas | `coordination.py`, `session.py`; SQLite local, propietario del SO | Es un canal de coordinación y diagnóstico, no un ejecutor duradero de tareas. No debe usarse su estado como prueba de terminación. |
| LANMON | Proyecto solicitado, inventario, asignaciones y perfiles → pool, checks, estados e incidencias | `apps/monitor/*`; SQLite, lock y sesión de monitor | Hay divergencias de proyecto, adquisición del propietario y agregados. DT-03/04/05/08/09. |
| WOL y automatizaciones | Parser → condiciones/grafo → UDP o transporte autorizado → resultados e historial | `commands/wol.py`, `tasking.JsonStore` | La secuencia conserva todo el archivo bloqueado durante la ejecución; varias políticas almacenadas no gobiernan el ejecutor. DT-06/10. |
| Acceso remoto | Autenticación, permisos y lista de comandos/RPC → servicio y proceso remoto | `apps/access/*`; usuarios/secretos separados, journal de configuración y estado de propietario | Hay autenticación y confirmación de identidad, pero DT-12 demuestra permisos insuficientemente separados por acción WOL. Este corte no certifica servicios instalados ni clientes externos. |
| Plugins | Paquete, firma/confianza y permisos → runtime/API autorizada → observaciones | `core/plugins/*`, `plugin_storage.py` | La API v2 puede confirmar terminación; la migración de código trusted sigue pendiente. La persistencia acepta esquemas futuros: DT-11. |
| Historial e importación | Eventos, copias y exportaciones → serialización, hashes y restauración | `history.py`, `persistence.py`, entradas VLF | Revisión de rollback e instantánea: DT-01. Reescritura completa del VLF y lectura completa del historial: riesgo de escala R-01. |

## Hallazgos confirmados

### DT-12 · Crítica · Un permiso WOL permite configurar y ejecutar comandos SSH

- **Origen:** `src/lanctl/apps/access/remote.py:17` y `:48`;
  `src/lanctl/apps/ip/interfaces/cli/commands/wol.py:507` y `:592`.
- La autorización remota asigna `wol.send` a todos los subcomandos de `wol`,
  incluido `configure`. Este último permite guardar una plantilla arbitraria
  `powerCommands`. Después, una acción de energía utiliza esa plantilla y la
  credencial SSH previamente vinculada al dispositivo.
- **Precondiciones:** usuario remoto autenticado con `wol.send`, dispositivo con
  protocolo/credencial SSH configurados y almacén utilizable por el proceso. No
  se ha demostrado acceso sin autenticar ni ejecución en cualquier host.
- **Reproducción:** `AuthorizationService` real, rol sintético con solo
  `wol.send`, runner local del adaptador y datos temporales. Permite configurar
  una plantilla inocua y solicitar su ejecución; el transporte SSH simulado recibe
  esa plantilla. No se ejecutó ningún comando en equipos externos ni se leyeron
  credenciales reales. No se requieren `system.configure` ni `device.connect`.
- **Impacto:** ampliación del permiso de encendido a modificación persistente y
  ejecución de comandos con las credenciales disponibles del equipo administrado.
- **Corrección prioritaria:** autorización por acción y por efecto; separar envío,
  configuración, administración de secuencias y ejecución de energía. Comprobar
  permisos también en el servicio compartido, sin confiar únicamente en el parser.
  Probar roles limitados y autorizados, variantes sintácticas y plantilla ya guardada.
  Documentar el endurecimiento manteniendo nombres, opciones e IDs públicos.

### DT-01 · Alta · Importación: rollback obsoleto y contenido distinto del validado

- **Origen:** `src/lanctl/core/persistence.py:136`, especialmente líneas 150–151.
- Se leen los destinos para rollback antes de adquirir sus locks. Un escritor
  puede confirmar una actualización en ese intervalo y una importación fallida
  restaura la versión anterior a esa actualización.
- `verify_export` cierra el ZIP validado y `import_storage` vuelve a abrir su ruta.
  Cambiar el archivo entre ambas operaciones permite importar contenido que no
  coincide con los hashes verificados. Requiere modificación concurrente del
  archivo local; no se ha demostrado una entrada remota sin autorización.
- **Reproducción:** actualización `old → concurrent-committed` antes del lock,
  segundo JSON inválido y rollback: queda `old`. En otra prueba, la revisión
  `verified` se sustituye tras verificar y se importa `not-verified`.
- **Impacto futuro:** pérdida de ediciones confirmadas y restauraciones no fiables.
- **Corrección:** preparar/validar una instantánea inmutable, adquirir los locks
  antes del snapshot de destinos y disponer de recuperación para commits parciales.
  Probar escritor concurrente, cambio de ZIP, fallo en cada escritura y reinicio.

### DT-02 · Alta · Materialización del proyecto deja un commit parcial

- **Origen:** `src/lanctl/core/projects/workspace.py:248`, escrituras desde línea 263.
- Devices, grupos, inventario físico y metadatos se reemplazan por separado bajo
  locks, sin journal de conjunto ni rollback. Un fallo en el segundo reemplazo
  conserva el primero y los metadatos anteriores.
- **Reproducción:** refrescar un VLF e inyectar `OSError` al escribir grupos cambia
  devices. La siguiente apertura acepta el conjunto parcial como workspace sucio.
- **Impacto futuro:** ediciones y guardados sobre un inventario que combina dos
  generaciones; dificultades de recuperación tras falta de espacio o interrupción.
- **Corrección:** materialización por generación o journal durable para los cuatro
  archivos. Mantener las comprobaciones de cambios pendientes y sesiones compartidas.
  Probar cada punto de fallo y recuperación antes de exponer el inventario.

### DT-03 · Alta · El proyecto solicitado al monitor no gobierna su inventario

- **Origen:** `src/lanctl/apps/monitor/commands.py:148` y `:858`; preparación de
  `InventoryAssignments` en `_run_foreground`.
- `--project`/`attach B` se registra como `session.projectId`, pero el proceso hijo
  recibe `child_environment(..., load_config())` del proyecto actualmente activo.
  No se resuelve el workspace solicitado para construir el contexto del trabajo.
- **Reproducción:** proyecto activo A, solicitud B: respuesta `projectId=B` y
  entorno del proceso hijo `activeProject=A`, con la base de A.
- **Impacto futuro:** sondeos y resultados atribuidos a otro proyecto. La selección
  global de las ventanas y el contexto fijado de un trabajo iniciado deben tener
  una política explícita y coherente.
- **Corrección:** resolver una sola instantánea del proyecto solicitado, validarla
  antes de crear sesión y pasarla al backend. Probar A/B, proyecto inexistente y
  cambio global durante el arranque sin redirigir escrituras ya iniciadas.

### DT-04 · Alta · Muestras y estados del monitor se mezclan entre proyectos

- **Origen:** `src/lanctl/apps/monitor/gui_service.py:88` y `:144`;
  `src/lanctl/apps/monitor/database.py:81`; selección en `projects/workspace.py:379`.
- La activación cambia las bases lógicas/físicas, pero no asigna una base monitor
  distinta. Las consultas de estados y muestras filtran por dispositivo, sin
  ámbito de proyecto. `device_state` usa únicamente `device_id` como clave.
- **Reproducción:** el inventario B contiene un equipo cuyo ID tiene una muestra
  de la sesión A en la base monitor común. `samples()` desde B devuelve esa muestra.
  No es una fuga entre cuentas demostrada; sí una mezcla entre proyectos del ámbito.
- **Impacto futuro:** gráficas, incidencias y presencia equivocadas, especialmente
  al reutilizar o copiar inventarios. La guarda de `action()` para otro proyecto
  evita ciertas acciones, pero no separa las lecturas.
- **Corrección:** decidir almacenamiento por proyecto o claves/consultas con ámbito
  explícito. Requiere migración versionada; no reasignar automáticamente datos
  históricos ambiguos. Depende del contrato de contexto de DT-03.

### DT-05 · Alta · LANMON puede tener dos propietarios o una sesión activa sin proceso

- **Origen:** `src/lanctl/apps/monitor/lifecycle.py:17` y `:37`;
  `src/lanctl/apps/monitor/commands.py:148` y `:172`.
- La lectura y eliminación de un lock obsoleto no forman una operación exclusiva.
  Un competidor puede reemplazar el lock antes de que el primero lo elimine.
- Se guarda la sesión como activa antes de crear el proceso y no se compensa un
  fallo de `Popen`; tampoco se espera una confirmación de disponibilidad del hijo.
  La parada envía una señal y cambia la sesión sin confirmar el fin del propietario.
- **Reproducciones:** pausa después de leer un lock inválido, adquisición de otro
  propietario y continuación: ambos objetos obtienen `owned=True`. Un fallo de
  creación del proceso deja una sesión persistida `active`.
- **Impacto futuro:** sondeos duplicados, estados contradictorios y bloqueo de
  posteriores inicios. La reutilización de PID durante la parada es un riesgo
  adicional que no se ha provocado en esta auditoría.
- **Corrección:** exclusión del SO y token de generación, estados de arranque/parada
  con confirmación, compensación y reconciliación tras fallo. Adoptar las garantías
  ya presentes en acceso remoto sin acoplar el dominio monitor a su implementación.

### DT-06 · Alta · Las políticas guardadas de secuencias WOL no se ejecutan

- **Origen:** `src/lanctl/apps/ip/interfaces/cli/commands/wol.py:395`, `:413`, `:435`.
- Se guardan `timeout`, `retry`, `onFailure`, `cooldown` y `maxAttempts`, pero el
  bucle llama a `_wake` con los argumentos generales. No aplica parada/reintento
  por paso, ni cooldown ni máximo de ejecuciones. El lock del archivo cubre
  también las esperas y llamadas de red de todos los pasos.
- **Reproducción:** falla el paso A con `onFailure=stop`; se ejecuta B. Una segunda
  ejecución inmediata también se permite con cooldown de una hora y máximo uno.
  Timeout/retry recibidos son 60/0 en lugar de los 2/3 almacenados para A.
- **Impacto futuro:** acciones de red que el operador esperaba impedir, bloqueos
  entre secuencias independientes y ausencia de progreso recuperable ante caída.
- **Corrección:** separar definición, ejecución y resultados; reservar la ejecución
  dentro de una transacción corta y aplicar las políticas explícitas. Conservar
  opciones CLI e IDs publicados. Añadir pruebas de fallo, dependencia, reintento,
  enfriamiento, cancelación y recuperación sin repetir efectos ya confirmados.

### DT-07 · Alta · El temporizador de guardado puede sobrevivir al cierre o morir sin recuperación

- **Origen:** `src/lanctl/core/projects/save_policy.py:107` y `:120`;
  integración en `src/lanctl/apps/ip/interfaces/cli/main.py:273` y `:328`.
- `stop()` espera un segundo y devuelve aunque el guardado siga ejecutándose.
  La lectura de configuración ocurre fuera del bloque que conserva vivo el ciclo.
- **Reproducciones:** un guardado bloqueado continúa después de retornar `stop()`;
  un `ValueError` en `load_config()` termina el hilo definitivamente.
- **Impacto futuro:** guardado que coincide con cierre/descarte y pérdida del
  autoguardado durante sesiones largas. Se ha confirmado el ciclo de vida, no
  una pérdida real de un VLF del usuario.
- **Corrección:** confirmar fin del escritor antes del cierre definitivo, recuperar
  fallos de configuración y definir el contexto del proyecto por ciclo. La consola
  física ya dispone de un propietario separado; esta revisión afecta al temporizador
  general utilizado por LANIP. Probar guardado lento, cierre y fallo transitorio.

### DT-08 · Media · La retención reescribe agregados históricos con muestras incompletas

- **Origen:** `src/lanctl/apps/monitor/database.py:138` y `:175`.
- Se recalcula cada bucket desde todas las muestras restantes y se sustituye el
  agregado anterior. Si la retención corta por la mitad un bucket, su siguiente
  cálculo pierde las muestras eliminadas.
- **Reproducción:** bucket con dos muestras, una fallida y otra correcta: 50 %.
  La limpieza elimina la primera y el siguiente agregado cambia a 100 % y una muestra.
- **Impacto futuro:** informes de disponibilidad y recuentos históricos incorrectos;
  el problema aumenta con retención frecuente y grandes historiales.
- **Corrección:** cerrar buckets antes de purgar, mantener agregados inmutables o
  acumuladores incrementales verificables. Probar cortes dentro y fuera del bucket,
  resoluciones 300/3600 y ausencia de doble contabilización.

### DT-09 · Media · Un fallo de envío al pool pierde tarea y capacidad

- **Origen:** `src/lanctl/apps/monitor/scheduler.py:35` y `:102`.
- Si `executor.submit` lanza una excepción, no se devuelve el semáforo; el scheduler
  ya retiró la tarea de la cola y añadió su clave a `inflight`.
- **Reproducción:** ejecutor que rechaza un envío: cola vacía, una entrada inflight
  y capacidad agotada. No hay futuro que ejecute el callback de limpieza.
- **Impacto futuro:** fallo de infraestructura o carrera con cierre puede dejar el
  planificador inutilizable o terminar el monitor, en lugar de recuperar el envío.
- **Corrección:** compensar toda adquisición provisional y coordinar submit/close;
  probar rechazo, cierre concurrente y recuperación sin duplicar la tarea.

### DT-10 · Media · Un timeout WOL se convierte en un error de envío distinto

- **Origen:** `src/lanctl/apps/ip/interfaces/cli/commands/wol.py:351`.
- La ruta de timeout utiliza `event` sin haberlo inicializado. El manejador externo
  captura ese `UnboundLocalError` y devuelve `WOL.SEND.ERROR` después del envío.
  Además, la condición falsa emite el diagnóstico de timeout aunque omita el envío.
- **Reproducción:** envío simulado correcto, host siempre offline y espera mínima:
  resultado `error`, mensaje `local variable 'event' referenced before assignment`.
- **Impacto futuro:** diagnóstico y clasificación incorrectos; obstaculiza las
  políticas de reintento de DT-06 y la trazabilidad del origen.
- **Corrección:** construir el evento en su rama real, conservar el origen y
  regenerar `errorList.txt`; probar timeout, condición falsa y fallo real de envío.

### DT-11 · Media · El almacén de observaciones modifica versiones futuras

- **Origen:** `src/lanctl/core/plugin_storage.py:21` y `:48`.
- `schemaVersion` se completa si falta, pero nunca se valida antes de leer/escribir.
- **Reproducción:** documento con `schemaVersion=999`; `load()` lo acepta y
  `put_observation()` lo modifica conservando esa versión.
- **Impacto futuro:** una versión antigua del programa puede sobrescribir datos
  producidos por un plugin más nuevo sin entender su contrato.
- **Corrección:** validación estricta de tipo/versión y migración explícita para el
  formato heredado. Probar versiones futuras, tipos incorrectos y conservación de
  bytes al rechazar. Coordinar con REF-P34-migration sin ampliar permisos.

## Riesgos adicionales observados por inspección

Estos puntos no se cuentan entre las 15 reproducciones anteriores.

| ID / gravedad | Evidencia y riesgo | Trabajo recomendado |
| --- | --- | --- |
| R-01 · Alta | `vlf.py:335` extrae, recalcula hashes y comprime el VLF completo por evento; `history.py:244` carga y ordena todo el historial antes de aplicar el límite. Coste proporcional al archivo por operación y contención entre escritores. | Medir con inventarios e historiales grandes; journal de eventos/batching e índices, conservando el formato público de exportación. |
| R-02 · Alta | `MonitorScheduler.close()` espera al pool; el timeout se pasa al handler, pero el executor no lo impone. Una extensión heredada que no retorne puede bloquear el cierre. En el escáner, la cancelación se comprueba después de `wait(FIRST_COMPLETED)`. | Deadlines y cancelación cooperativa para código del Core; aislamiento terminable para extensiones. Vincular a REF-P34-migration. No declarar terminado un hilo por dejar de esperarlo. |
| R-03 · Media | `verify_export` lee cada entrada ZIP íntegra sin los límites de tamaño/número que sí aplica el lector VLF. Una importación local especialmente grande puede agotar memoria/disco. | Límites previos, streaming, validación de manifiesto y duplicados. Integrar en REF-DATA-import. No se ejecutó una carga que agotara recursos. |
| R-04 · Media | `apps/access/remote.py:166` usa `capture_output=True` y aplica `MAX_OUTPUT` después de recopilar la salida. El límite de respuesta no limita memoria durante la ejecución. | Lectura incremental con presupuesto de bytes y cancelación; pruebas con productor de salida acotado. |
| R-05 · Alta | `MonitorDatabase._migrate` ejecuta varios DDL y actualiza `user_version` al final, sin transacción explícita dentro del script. Una interrupción puede dejar columnas añadidas y versión antigua. | Migración atómica o recuperable, backup y pruebas de interrupción entre sentencias y dos primeros arranques simultáneos. |
| R-06 · Media | `IncidentManager.open` realiza list/búsqueda/save sin exclusión del conjunto, y `IncidentRepository.save` lee transiciones antes de su transacción. | Exclusión/constraint para incidencia abierta por ámbito-dispositivo-causa y actualización atómica de transiciones; comprobar concurrencia real. |
| R-07 · Media | `coordinator` conserva estados de observación; comandos reclamados pasan a delivered antes del handler. Un fallo del handler aborta el bucle y puede dejar otras órdenes entregadas sin ejecutar. | Confirmación por orden y reconciliación de entregadas; límites y estados documentados. No repetir automáticamente acciones con efectos no idempotentes. |

La confianza/firma de plugins y la revocación del runtime heredado conservan las
limitaciones ya documentadas en P40/P42 y REF-P34-migration. No se ha creado ni
autorizado un editor oficial. Se mantienen las prohibiciones remotas de rutas,
pero DT-12 demuestra que la autorización por nombre de comando es demasiado
amplia para todos los efectos que agrupa `wol`.

## Plan y dependencias para las correcciones

El orden prioriza integridad y contexto antes de nuevas capacidades. Cada fila
requiere validación y plan de archivos antes de implementar, con regresiones
específicas y suite pertinente al terminar. No se modifica el contrato público
para ocultar un fallo ni se reinterpreta la versión estable anterior.

| Orden / tarea | Objetivo y archivos principales | Dependencias | Riesgo de implementación / impacto |
| --- | --- | --- | --- |
| 0 · REF-ACCESS-wol-permissions | DT-12: `apps/access/remote.py`, servicio/comandos WOL, tests de autorización | Cerrar permisos por acción antes de extender o portar el ejecutor | Crítico; usuarios remotos, credenciales vinculadas y acciones en equipos. |
| 1 · REF-DATA-import | DT-01 y R-03: `core/persistence.py`, `tests/test_persistence.py` | Primitivas de transacción existentes | Alto; importación/restauración y datos confirmados. |
| 2 · REF-DATA-workspace | DT-02: `core/projects/workspace.py`, pruebas de workspace/guardado | Diseñar recuperación compatible con el journal devices/groups; puede desarrollarse independientemente de 1 | Alto; todos los launchers y proyectos compartidos. |
| 3 · REF-MON-context | DT-03/04: `monitor/commands.py`, `gui_service.py`, `database.py`, contexto de proyecto y regresiones | Definir identidad del trabajo y política de muestras históricas antes de migrar | Alto; LANMON, consultas y atribución por proyecto. |
| 4 · REF-MON-lifecycle | DT-05/09, R-05/06: `monitor/lifecycle.py`, `sessions.py`, `commands.py`, `scheduler.py`, `database.py` | Contrato de propietario/contexto del punto 3; reutilizar garantías, no dependencias de interfaz | Alto; servicios, cierre, arranque y datos monitor. |
| 5 · REF-DATA-autosave | DT-07: `core/projects/save_policy.py`, integración de ciclo CLI, regresiones | DT-02 para recuperar materializaciones incompletas; preservar el propietario independiente de consolas físicas | Alto; cierre y guardado de LANIP; coordinación técnica con GUI-DESIGN si necesita adaptar cierre. |
| 6 · REF-WOL-execution | DT-10 primero, después DT-06: `commands/wol.py`, `core/tasking.py`, pruebas WOL | Clasificación fiable del resultado antes de políticas; conservar CLI e IDs | Alto; secuencias y efectos de red. |
| 7 · REF-MON-retention | DT-08: `monitor/database.py`, mantenimiento y pruebas métricas | Ámbito/migraciones del punto 3 y 4 | Medio; histórico e informes. |
| 8 · REF-PLUGIN-storage | DT-11: `core/plugin_storage.py`, regresiones | Coordinar antes de REF-P34-migration; sin nueva confianza ni permisos | Medio; compatibilidad de observaciones. |
| 9 · Rendimiento y transporte | R-01/02/04/07: historial/VLF, ejecutores, adaptador remoto y coordinador | Garantías anteriores; mediciones antes de optimizar | Medio/Alto según ruta; consumo y capacidad de cancelar. |

## Verificación y límites

Las reproducciones se ejecutan con `LANCTL_DATA_DIR` temporal, sin enviar WOL,
sin lanzar el monitor real ni terminar procesos ajenos. Se inyectan fallos de
disco/envío y pausas en límites de concurrencia; las escrituras, ZIP, SQLite y
políticas probadas son las implementaciones reales. La prueba del singleton usa
dos competidores en hilos para controlar el intercalado; no certifica exclusión
entre procesos de dos cuentas instaladas.

Script local: `.tool-reports/audit_data_tasks_20261024.py`.
Resultado local: `.tool-reports/data-tasks-probes-20261024.json`.
Los 15 resultados `confirmed=true` significan **defectos reproducidos**, no
correcciones aprobadas. Los artefactos de trabajo no se versionan. Cada apartado
anterior describe el escenario para convertirlo en una regresión permanente.

La suite integral aislada, con `legacy_gui` y navegador habilitados, finalizó con
**1.690 aprobadas, 1 fallo, 1 omisión POSIX y 1.008 subpruebas aprobadas** en
396,71 s. El único fallo fue la vigencia de `reference/catalog.js`: se estaban
añadiendo documentos mientras se ejecutaba la suite. No fue un fallo de producción.
La referencia regenerada supera por separado sus **2 pruebas** (0,86 s), incluido
el caso que fallaba. Los controles finales y límites quedan en
[BACKLOG-VERIFICATION.md](BACKLOG-VERIFICATION.md).
No se presenta esta ejecución como una integral con cero fallos ni se reutilizan
las cifras de cobertura del corte anterior. Evidencia: `.tool-reports/data-tasks-audit-20261024.log`
y `.xml`.

Fuera de certificación: CI remota, instalación/portable, Linux y sus cuentas de
servicio, varias NIC, red física, SSH externo, estrés sostenido y cortes reales de
alimentación. La auditoría combina seguimiento de rutas y pruebas; no pretende
haber probado todas las intercalaciones de todos los módulos.
