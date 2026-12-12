# Comprobación del backlog

## P122 — cierre al navegar en LANIP TUI (04/11/2026)

- Reproducción previa en PTY POSIX con entrada de texto real: dos flechas abajo
  consecutivas daban `ESC` en la primera lectura; `select` indicaba que no había
  más entrada aunque `[` seguía en el búfer de Python. La orden Esc llega a
  `_begin_close`, que puede finalizar normalmente sin registrar una excepción.
- Corrección en `apps/ip/interfaces/tui/keyboard.py`: lectura sin precarga y
  decodificación por carácter; secuencias CSI/SS3 desconocidas o incompletas no
  se convierten en Esc ni dejan sus parámetros en el prompt.
- `tests/test_tui_posix_navigation.py` usa pseudoterminales reales. Incluye
  proceso TUI con datos/rutas temporales y sondeo desactivado: selección
  1 → 26 → 15 de 40 dispositivos, salida solo tras Esc y restauración de modo
  canónico/pantalla. No es una prueba del binario instalado ni de red.
- 113 pruebas y 19 subpruebas aprobadas en la selección de navegación POSIX,
  TUI, render, componentes y preferencias compartidas. Ruff y formato de los
  archivos Python afectados, catálogo de errores regenerado/comprobado,
  referencias CLI/web, higiene y `git diff --check` correctos.
- No hay textos de producto nuevos ni cambios de permisos, datos o contratos.
  Se conserva el lector Windows y se prueban sus contratos existentes; no se
  ha realizado un recorrido nativo Windows ni la suite completa.
- El `lanip` del sistema apunta a `/opt/lanctl/lanip`: requiere reconstrucción
  y actualización para incorporar esta corrección. Pendiente confirmar la
  plataforma/versión del incidente del usuario y verificar su instalable.

## Auditoría y viabilidad multilenguaje — 24/10/2026

Base: `9f0722c8f15c03cd55e80ac5d6809b94b3db6bf0`, versión `0.3.4-alpha.1`.
El árbol estaba limpio al empezar; documentación en `codex/data-tasks-audit`.
El usuario aclara que el objetivo es valorar una migración, pide registrar los
hallazgos y amplía la evaluación a C#/.NET, Rust, Go, arquitectura híbrida y
bibliotecas Python propias en C/C++. No se implementan correcciones ni migraciones.

- Se añaden **12 defectos: 1 Crítico, 7 Altos y 4 Medios**, con 15 observaciones
  reproducidas, y **7 riesgos por inspección**. Detalles y casos en
  [DATA-TASKS-AUDIT-2026-10-24.md](../../.docs/lanctl/cleanup-2026-12-12/docs/DATA-TASKS-AUDIT-2026-10-24.md).
- La evidencia local usa datos temporales, transportes simulados, fallos inyectados
  y barreras; no se ejecutan comandos en equipos ni se usan credenciales reales.
  Los 15 `confirmed=true` del JSON indican defectos presentes, no correcciones.
- La prioridad pasa a **REF-ACCESS-wol-permissions**, seguida de integridad de
  importaciones/workspaces y contexto/ciclo del monitor. No se alteran cierres
  anteriores ni se da por resuelto el bloqueo de firmas P40/P42.
- MIG-01 queda completada como evaluación documental inicial. MIG-02 a MIG-06
  quedan pendientes, con dependencias y riesgo en
  [LANGUAGE-MIGRATION-ASSESSMENT-2026-10-24.md](../../.docs/lanctl/cleanup-2026-12-12/docs/LANGUAGE-MIGRATION-ASSESSMENT-2026-10-24.md).
  No hay benchmarks de los candidatos ni decisión de retirar Python.


Ruff, formato (529 archivos), Bandit al umbral de CI, pip check, catálogo de
1.623 puntos y referencia CLI pasaron durante la revisión. Referencia web,
higiene y `git diff --check` correctos al cierre. La configuración local conserva
el SHA-256 anterior. El diff confirma que no cambian fuentes, tests, packaging,
dependencias, workflows ni catálogo de errores; los contratos públicos y permisos
permanecen iguales porque no se modifica su implementación.

Un primer intento de comprobación focalizada nombró además un archivo inexistente
`tests/test_cli_reference.py` y no ejecutó pruebas. Se corrigió la selección al
archivo real de referencia web; la CLI se verifica mediante su generador `--check`.

Evidencia local no versionada: `.tool-reports/audit_data_tasks_20261024.py`,
`data-tasks-probes-20261024.json`, `data-tasks-audit-20261024.log`/`.xml`,
`data-tasks-reference-final.xml`, `migration-inventory-20261024.json`.
Solo cambian BACKLOG, esta verificación, los dos informes nuevos y la referencia
web generada. No se compila, instala, publica ni certifica
una versión estable. Las correcciones registradas siguen pendientes.

## P69 — separación de preferencias por interfaz y launcher (22/10/2026)

Validación y planificación antes de implementar:

- Dependencias resueltas: REF-P69-settings (validación y autorización atómica)
  y REF-P69-remote-lifecycle (recuperación de backend). Se conservan ambas.
- Objetivo: una lista explícita de preferencias de usuario, filtrada por
  interfaz y launcher tanto al consultar como al guardar. Ocultar datos internos
  y campos automáticos sin eliminarlos de la configuración persistente.


Implementación y efectos revisados:

- `core/settings_policy.py`: registro explícito por interfaz y dominio de launcher;
  una nueva clave del esquema no se convierte automáticamente en preferencia.
  `preference_visible` y `restriction` comparten la misma regla; el guardado sigue
  validando el lote completo y conserva los permisos administrativos del backend.
- `apps/suite/settings.py`: filtra programa y proyecto, incluidos objetos agregados
  de acceso remoto para no divulgar campos desconocidos futuros. Mantiene los valores
  ocultos, los snapshots de proyecto y las transacciones. La conversión de formulario
  comparte nombres canónicos y admite las columnas CLI/TUI separadas por comas.
- `apps/wire/tui/settings.py`: mantiene su archivo propio; valida claves, tipos,
  límites y columnas antes del guardado bajo lock, conservando anchuras no enviadas.
  No incorpora preferencias LANIP ni escribe la configuración general.


## REF-P69-remote-lifecycle: validación y plan — 22/10/2026


Conflictos identificados: el supervisor no publica confirmación; los procesos
independientes conservan el endpoint antiguo; la parada descarta al propietario
antes de comprobar su fin; el guardado del programa ocurre después del backend.
Los ámbitos user/service pueden resolver al mismo archivo (portable/desarrollo).

Plan previo a código: añadir estado privado de ejecución con revisión e identidad,
parada/arranque confirmados y registro duradero de recuperación. Coordinar el
guardado final de preferencias con ese registro; compensar solamente los campos
propios y conservar cambios concurrentes en HTTPS, usuarios y sesiones. No copiar
credenciales al registro ni regenerar una clave existente. Recuperar un intento
interrumpido antes de aceptar otro y conservar evidencia si la reparación falla.

Archivos previstos: `apps/access/settings.py`, nuevos auxiliares de ciclo de vida,
`processes.py`, `runtime.py`, `service.py`, servidor SSH y adaptadores
`apps/suite/settings.py`, `commands/settings.py`, `commands/access.py`. Mantener
firmas públicas, permisos, argumentos y formatos existentes mediante metadatos
aditivos privados. Pruebas: fallos de escritura, arranque, confirmación, parada,
cambio de ámbito, PID reutilizado, concurrencia y recuperación tras interrupción;
después suite completa aislada, referencias, catálogo e higiene.


Dependencia encontrada durante la implementación: un lector de `users.json`
podía perder el almacén cuando otro componente lo migraba a `users.dc`. Se añade
`apps/access/store.py` al alcance para bloquear conjuntamente ambas rutas y
conservar el lector/escritor compatible después del renombrado. La transacción
de preferencias no migra ni copia credenciales. El arranque privado del hijo en
`bootstrap/lanip.py` evita inicializar la configuración de programa mientras su
padre mantiene el bloqueo esperando confirmación; `bootstrap/lanctl.py` reintenta
la reparación al abrir el programa interactivamente y conserva el diagnóstico
si requiere elevación o no puede terminarla.

### Implementación de REF-P69-remote-lifecycle

- Compensación de campos SSH/vista forzada y claves creadas por esta operación;
  no copia credenciales ni restaura snapshots de usuarios/sesiones/HTTPS.
  No rota claves preexistentes. Los permisos POSIX anteriores se restauran al
  reemplazar la configuración; los archivos nuevos del servicio usan su grupo.
  Windows conserva la política de ACL del directorio instalado.
- Arranque con registro del PID real del hijo, identidad y token antes de abrir
  el socket, más confirmación de revisión después del bind. Se contempla el
  wrapper de Python de Windows, cuyo PID puede diferir del intérprete hijo.
  Un fallo de registro o confirmación termina al hijo identificado.
- Parada mediante handle/identidad en Windows y pidfd en Linux; no confunde
  denegación con proceso ausente. El supervisor conserva un hilo que no termina,
  confirma revisiones y distingue propietarios incluso dentro del mismo proceso.
  Cambios de endpoint/ámbito detienen el listener anterior antes del siguiente.
  El ámbito de archivos se conserva separado del tipo de proceso antiguo.
- El servidor SSH cierra sus transportes al detenerse. HTTPS puede cerrarse
  antes de arrancar su bucle sin quedar bloqueado. El estado consultable incluye
  listeners confirmados del servicio y excluye los tokens privados nuevos.
- Recuperación al abrir LANCTL interactivamente y antes de otra modificación
  remota, manteniendo elevación y denegaciones del catálogo remoto. Si falla,
  conserva registro/origen y permite abrir la interfaz para resolverlo; no
  anuncia éxito ni acepta un cambio remoto que oculte ese estado pendiente.

Regresiones nuevas: **43**, con procesos SSH reales, inyección antes/después de
escrituras atómicas, fallo de clave/permisos, confirmación ausente, parada fallida,
interrupción abrupta en otro proceso, ámbito compartido/separado, supervisor
duplicado, PID reutilizado, migración de almacén abierto y conflicto concurrente.
Las expectativas de adaptadores anteriores se actualizan para interceptar el
límite transaccional real, sin eliminar pruebas de autorización. La pasada
integral final se ejecuta después de corregir el caso de proceso independiente
con archivos del ámbito de servicio; las pasadas interrumpidas no son evidencia
de aprobación.

Límites de certificación: falta CI remoto sobre estas fuentes e instalación
Windows/portable y Linux con cuenta de servicio real, ACL/grupo y SSH externo.
El supervisor probado aquí es el mismo código embebido, no una certificación
del gestor de servicios del sistema. Los backends antiguos sin confirmación de
propietario requieren actualización/reinicio. No se publica una versión estable
ni se cambia `0.3.4-alpha.1`. Se desbloquea continuar P69/P71; permanecen abiertos
sus alcances de interfaz y distribución, REF-P34-migration, REF-P47-interface,
REF-P50-session y el editor/firma oficial de P40/P42.

## REF-P69-settings: validación y plan — 22/10/2026


Archivos previstos: `core/settings_catalog.py`, nueva política compartida,
servicio de aplicación en `apps/suite`, adaptador remoto en `apps/access`,
`commands/settings.py`, `settings_menu.py` suite/desktop y editor TUI.
Conservar firmas RPC/CLI, IDs públicos y formato persistente. Las rutas
internas se conservan en almacenamiento y opciones CLI locales explícitas;
el catálogo de preferencias no concede administración por categoría.


Hallazgo estructural adicional: el backend remoto inicializa varios archivos,
genera claves y arranca/detiene procesos. Una excepción posterior no equivale
a una transacción reversible. Registrar **REF-P69-remote-lifecycle** antes de
ampliar ese ciclo: preparación sin efectos, compensación y confirmación del
proceso propietario (riesgo Alto). Esta corrección garantiza rechazo de
validación/autorización antes de escribir y elimina el éxito falso tras una
denegación; no certifica recuperación transaccional ante caída del proceso.

### Implementación y comprobación de REF-P69-settings


Artefactos locales: `.tool-reports/p69-complete.log`, `p69-complete.xml`,
`p69-complete.coverage`, `p69-coverage.json`, `p69-contracts.json` y
`p69-verification.json`. La primera integral terminada registró cuatro fallos
(una expectativa del parser TUI y tres pruebas dependientes del entorno);
las 56 pruebas relacionadas pasan tras corregir sus fixtures y expectativas.
La repetición completa anterior es la evidencia final, no ese primer intento.


- Servicio `apps/suite/settings.py` con contexto de interfaz/launcher/ámbito
  construido por cada adaptador. Política en `core/settings_policy.py` y
  validadores compartidos; las denegaciones se aplican también al guardar.
- Validación del lote completo: tipos, números finitos, enum, direcciones en
  texto, consistencia del teclado y monitor. Una denegación o validación fallida
  no modifica el archivo de configuración. Los formularios TUI obsoletos se
  rechazan cuando cambia el proyecto; los adaptadores mantienen `project_call`.
- El servicio remoto valida endpoint, colisiones, clave existente y puerto
  antes de inicializar almacenes. El backend de servicio exige elevación
  real; el backend de usuario conserva su operación sin UAC. No se concede
  administración local por tener un rol remoto. Los cambios de proyecto
  remotos exigen también `project.manage`, sin sustituir `system.configure`.
- `ContextVar` fija las rutas de usuario/servicio sin modificar el entorno
  global. El arranque recibe ámbito y entorno explícitos. Una revisión durante
  la primera suite detectó esa transmisión pendiente: ejecución interrumpida,
  corrección y regresión añadidas antes de repetir la suite completa.


Incidencia de verificación: una prueba antigua simulaba `_capture` del TUI;
al retirarse la dependencia del parser, dejó de interceptar el guardado y
cambió `workers` local a 128. Se restauró **64**, valor indicado por el usuario,
conservando el resto del documento. La prueba ahora intercepta el servicio y
las ejecuciones posteriores usan una raíz de datos aislada. Cinco pruebas de
rutas por defecto/heredadas ahora limpian explícitamente las variables de entorno.
Las expectativas antiguas de éxito tras denegación y edición de rutas por
catálogo se sustituyen por rechazo o por su opción CLI local compatible;
no se omiten ni se marcan xfail.

Límite histórico de aquella pasada, resuelto por REF-P69-remote-lifecycle en
la sección inicial de este documento: un fallo de disco/arranque después de la preautorización
puede dejar efectos en el backend aunque la configuración de programa no se
guarde. REF-P69-remote-lifecycle queda como próxima prioridad; el cierre total
de REF-P69-settings y la ampliación administrativa de P69/P71 esperan esa
refactorización. No se han ejecutado una instalación ni CI remoto de estas
fuentes, ni se ha publicado una versión estable.

## REF-P84-session: validación y plan — 22/10/2026


Plan: propietario compartido en `core/projects/console_session.py`, adaptadores
`apps/wire/cli/main.py`, `apps/rack/cli.py`, `apps/wire/tui/app.py` y un callback
opcional compatible en `core/interactive_console.py`. Un temporizador por
consola persistente, contexto explícito por operación/guardado, renovación de
servicios e invalidación de formularios antiguos. El cierre permite guardar,
salir conservando el workspace o cancelar; un error de guardado mantiene abierta
la consola. Los comandos aislados no preguntan ni crean temporizadores.

Verificación prevista: regresiones con VLF real para cierre, todos los modos,
cancelación, errores, temporizador/reintento/limpieza, cambios entre proyectos,
bases externas, edición concurrente y permisos/contratos. Después, suite
completa, catálogo, referencias, análisis estático e higiene. Solo se implementa
esta tarea; REF-P69-settings será la siguiente prioridad disponible.

### Resultado funcional REF-P84-session

- Reproducción previa: tres regresiones fallidas, cierre sin VLF en LANWIRE
  y escrituras dirigidas al proyecto anterior en ambas consolas. Evidencia:
  `.tool-reports/p84-session-before-tests.log`.
- `core/projects/console_session.py`: propietario por consola, reutilizado
  entre entrada/adaptador, sin duplicarlo en llamadas anidadas a la misma base.
  Un destino explícito diferente recibe su propio propietario. Un único hilo
  mantiene los plazos de los proyectos observados; cada guardado lleva su
  contexto y la política común. No adopta un proyecto nuevo solo porque cambie
  la selección mientras espera. Los errores de temporizador/configuración se
  registran con origen y permiten reintento; el aviso pendiente está acotado.
- CLI LANWIRE y CLI/TUI LANRACK renuevan el procesador/servicio solo al cambiar
  la base. Las rutas explícitas permanecen fijas. Los contextos de preferencias
  conservan su baseline para que guardar ajustes desde una base fijada no
  vuelva a seleccionar accidentalmente el proyecto anterior.
- TUI LANWIRE: renueva inventario y procesador; invalida formularios, selección,
  navegación, confirmaciones y comandos pendientes de otro proyecto. La tecla
  que provocó el refresco no se aplica al nuevo inventario. El cierre con
  confirmación suspende/restaura la pantalla, permite cancelación y conserva
  la consola si falla el guardado. Se restaura el manejador de coordinación.
- `core/interactive_console.py`: callbacks opcionales de cierre y avisos,
  compatibles con las invocaciones anteriores. EOF/interrupción de entrada
  principal cierra sin preguntar; interrumpir una confirmación la cancela.
  Los comandos aislados no arrancan hilo ni preguntan y devuelven error si
  falla el guardado de cierre. `n` no borra datos del workspace.
- La parada espera a la escritura en curso; no queda un hilo escribiendo tras
  la salida. Un cierre aceptado bloquea nuevas ejecuciones del temporizador.
  Las excepciones de interfaz también liberan el propietario y la terminal.


La primera suite integral detectó cuatro fallos (1.540 correctas, 648
subpruebas y una omisión). Se corrigió una suspensión innecesaria de la pantalla
al salir sin callback; los avisos vacíos tampoco suspenden la TUI. El doble de
RackService en `tests/test_interactive_launchers.py` recibe una ruta temporal
válida y conserva las aserciones sobre reutilización del servicio. La prueba
de recuperación tras fallo de revocación en `tests/test_plugin_process_runtime.py`
espera, con límite de cinco segundos, a que termine la limpieza anterior antes
de reintentar: `cleanupError` podía aparecer mientras `cleanupPending` seguía
activo. Conserva las comprobaciones de denegación de nueva generación y muerte
real del proceso. No se cambia el runtime de plugins ni su contrato asíncrono.
La salida inicial se conserva en `p84-session-first-complete.log`/`.xml`.

### Verificación integral final de REF-P84-session — 22/10/2026

- **1.545 pruebas y 648 subpruebas correctas**, cero fallos y errores;
  **458,42 segundos**. Una omisión específica de pipes POSIX en Windows:
  `test_partial_ipc_frame_cannot_bypass_activation_timeout`. JUnit: 2.194 casos
  contando las subpruebas. Incluye pruebas heredadas y navegador Edge.
- **Cobertura combinada con ramas: 71,8304 %**, umbral 60 % superado.
  Sentencias: 75,3891 %; ramas: 61,1088 %. Informe:
  `.tool-reports/p84-session-complete-coverage.json`.
- **124 pruebas enfocadas correctas** tras reparar los cuatro fallos iniciales;
  evidencia en `p84-session-repair-regressions.log`. Incluye las 48 nuevas,
  las consolas existentes y procesos reales de plugins.
- Ruff/formato, Bandit al nivel exigido, dependencias, catálogo, referencias,
  compilación, higiene y diff correctos. Sin cambios de fuentes durante esta
  última ejecución completa; después se cierra la documentación.

REF-P84-session completada. Se resuelve la dependencia del ciclo de vida físico
de P84/P88 y se puede pasar a su certificación integrada. La siguiente tarea
recomendada es **REF-P69-settings**; REF-P34-migration, P40/P42, REF-P47-interface,
REF-P50-session y las certificaciones externas conservan su estado pendiente.

Comando integral de este ciclo (PowerShell):

```powershell
$env:COVERAGE_FILE='.tool-reports/p84-session-complete.coverage'
```

Evidencias locales: `p84-session-regressions.log`, `p84-session-related.log`,
`p84-session-complete.log`/`.xml` y `p84-session-contracts.json` dentro de
`.tool-reports/` (no versionado). Se conserva `0.3.4-alpha.1`; las fuentes se
trabajan en `codex/ref-p84-session` sobre los cambios locales anteriores,
que se han conservado. No se construye, instala ni publica una distribución.
Las pruebas de terminal utilizan streams simulados y entrada controlada;
la certificación manual de terminales nativas y la matriz remota de GitHub
sobre estas fuentes siguen pendientes. P40/P42 mantiene su bloqueo de editor
oficial. No se presenta este resultado como una versión estable.

## REF-P84-save-modes: validación y plan — 22/10/2026


Hallazgo adicional: las consolas físicas no conectan el temporizador ni la
política de cierre a su ciclo de vida, y retienen su servicio al cambiar de
proyecto. Se separa **REF-P84-session** para diseñar ese ciclo sin reutilizar
un proyecto distinto al de la edición. Este hallazgo no bloquea el disparador
por mutación; los demás modos se verificarán con sus disparadores explícitos,
sin presentar las consolas como conectadas al temporizador/cierre.

Verificación prevista: reproducción previa en CLI/TUI, VLF real, todos los
modos y extensiones de política, errores de escritura, operaciones parciales,
lecturas, guardado único, locks liberados, proyecto fijado, base externa y
concurrencia. Después: suite completa, contratos, catálogo, referencias e higiene.

### Resultado funcional REF-P84-save-modes

- Reproducción anterior a la corrección: creación CLI ausente en el VLF y
  elemento eliminado desde TUI todavía presente en el archivo guardado; dos
  regresiones fallidas en `p84-save-before-tests.log`.
- `core/projects/physical_mutations.py` y `core/session.py`: las escrituras
  confirmadas marcan únicamente la operación local y el inventario esperado.
  Se fija la selección durante la operación, se agrupan llamadas anidadas y
  se llama a la política después de liberar los locks. Las escrituras de otro
  hilo no convierten una consulta local en un guardado.
- `apps/wire/cli/commands.py`, `apps/wire/tui/app.py`, `apps/rack/cli.py`:
  creación, edición, puertos, conexiones, eliminación y comandos por lotes
  aplican el límite compartido. Un error de guardado conserva los cambios,
  devuelve error al CLI y mantiene la TUI operativa. Si un lote anterior a esta
  corrección admite commits parciales, se conservan y se refresca la vista,
  manteniendo el error original; no se presenta el lote como transaccional.
- `core/projects/physical.py`: la importación explícita utiliza la política
  del proyecto elegido y conserva el archivo de origen.
- Un fallo de VLF conserva el origen real en
  `LANCTL.Project.Physical.Autosave`, registra que la base ya fue modificada y
  pide reintentar el guardado. Si además falló la operación, su excepción
  original no se sustituye por el error del guardado.


Verificación relacionada: 202 casos correctos y dos pruebas de navegador
omitidas en esa ejecución enfocada. Comprobación final enfocada con navegador
habilitado: **66 casos correctos**, sin omisiones (32 nuevos más sincronización
de proyecto y adaptador de launchers). Evidencias en
`.tool-reports/p84-save-related.log` y `p84-save-final-focused.log`.

### Verificación integral final — 22/10/2026

Fuentes finales de `codex/ref-p84-save-modes`, versión `0.3.4-alpha.1`,
conservando las modificaciones locales de los ciclos anteriores. Se mantuvieron
sin cambios durante la ejecución completa; solo se cerró la documentación después.

- **1.497 pruebas y 648 subpruebas correctas**, cero fallos/errores y una
  omisión de pipes POSIX en Windows:
  `test_partial_ipc_frame_cannot_bypass_activation_timeout`.
  Duración: 397,32 segundos; JUnit registra 2.146 casos con las subpruebas.
  Incluye pruebas heredadas y navegador Edge sin interfaz visible.
- **Cobertura combinada con ramas: 71,4203 %**, umbral 60 % superado.
  Sentencias: 75,0052 %; ramas: 60,6347 %.
- Ruff y formato correctos (517 archivos), Bandit sin hallazgos en el nivel
  exigido y `pip check` correcto. No cambian dependencias.
- Catálogo actualizado: **1.556 puntos**; referencias CLI/web, higiene y
  `git diff --check` correctos. No cambian comandos, opciones ni IDs públicos.
- **1.217 firmas de funciones/métodos públicos conservadas**, tres adiciones,
  ninguna retirada o modificada. El cotejo AST de este ciclo excluye funciones
  locales y clases privadas. Los contratos de plugins no se han modificado;
  las regresiones de permisos, RPC, contexto, VLF y concurrencia pasan.


Comando integral reproducible (PowerShell):

```powershell
$env:COVERAGE_FILE='.tool-reports/p84-save-complete.coverage'
.venv/Scripts/python.exe -m coverage json -o .tool-reports/p84-save-complete-coverage.json --fail-under=60
```

Evidencias locales ignoradas: `p84-save-complete.log`, `p84-save-complete.xml`,
`p84-save-complete-coverage.json`, `p84-save-contracts.json` y
`p84-save-bandit.log`, dentro de `.tool-reports/`. La suite final y el umbral
de cobertura terminaron con código 0.

REF-P84-save-modes queda completada para el disparador de mutación. Desbloquea
el diseño de sesión de **REF-P84-session**, siguiente tarea recomendada antes
de REF-P69-settings. Cierre/temporizador y renovación de los servicios de
consola continúan pendientes; no se declaran cubiertos por estas pruebas de
disparadores explícitos. Siguen pendientes las adaptaciones de plugins,
editor oficial, CI de estas fuentes y certificación de distribuciones.

## REF-P34-runtime: validación y plan — 21/10/2026

Dependencias comprobadas: concesiones por generación de `authorization.py`,
registro compartido y confianza del editor, limpieza diferida fuera de locks,
contratos tipados de funciones/eventos y proceso aislado existente. No depende
de crear un editor oficial: las firmas reales de P40/P42 siguen pendientes.
El runtime `trusted` anterior conserva su contrato en proceso y su aviso de
reinicio; no se migran paquetes ni permisos automáticamente.

Objetivo: una ejecución cancelable con contrato explícito para nuevos paquetes
aislados (`runtimeApiVersion: 2`), RPC JSON versionado ligado a la generación,
validación de permisos en el host y callbacks retirados al revocar. El cierre
debe confirmar la muerte del proceso; una limpieza fallida no habilita otra
generación. El RPC permite únicamente operaciones y tipos declarados, nunca
objetos pickle, imports elegidos por el emisor ni acceso al gestor del host.


### Resultado funcional y revisión de dependencias REF-P34-runtime

- Nuevos `runtime_protocol.py`, `process_api.py` y `process_runtime.py`: JSON
  acotado por versión/generación, catálogo explícito, callbacks y permisos por
  llamada. Un contexto RPC evita volver a ejecutar callbacks `trusted` dentro
  del host. Los contratos anteriores y sus IDs no cambian.
- `authorization.py`, `api.py` y `manager.py`: registro y revocación comparten
  una transacción; ninguna inserción tardía sobrevive a la revocación. La
  limpieza se ejecuta fuera de locks. Se conserva el proceso si falla el
  cierre, se bloquea la nueva generación y se exponen diagnóstico y confirmación
  local. Sustitución/desinstalación comprueban el cierre antes de cambiar archivos;
  la instalación usa una copia temporal verificada del LCP para ambas fases.
- `isolated_runtime.py`: v1 también tiene plazo de cierre independiente del
  manifiesto, conserva referencias ante fallo y vigila la muerte del propietario.
  Corregidas firmas HANDLE de Win32 y completada la denegación de creación,
  sustitución y señalización de procesos mediante eventos de auditoría Python.
  Se usan canales exclusivos por generación; no hay locks de datos compartidos
  con el worker que puedan quedar abandonados al terminarlo.
- `models.py`, manual generado y `LCP.md`: selección explícita de API v2 y
  compatibilidad v1/trusted. El catálogo v2 no promete operaciones sin adaptador
  ni un sandbox del sistema operativo. La firma/editor de los paquetes oficiales
  sigue pendiente; no se crea confianza nueva.
- Siete entradas de empaquetado: `freeze_support()` antes del arranque de la
  aplicación. Dependencia confirmada en la [documentación de PyInstaller](https://pyinstaller.org/en/stable/common-issues-and-pitfalls.html#multi-processing).
  Límites/terminación contrastados con [multiprocessing](https://docs.python.org/3/library/multiprocessing.html)
  y [Job Objects de Windows](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects).
  Eventos de proceso contrastados con la [API os de Python](https://docs.python.org/3.11/library/os.html).

Pruebas nuevas en `test_plugin_process_runtime.py` y ampliadas en
`test_plugin_revocation.py`: callbacks reales, caída del host incluso sin Job,
hilos no cooperativos, dependencia revocada, firma/permisos conservados,
generaciones antiguas, presupuesto, frames corruptos, prohibiciones nativas,
cierre fallido, conservación de archivos y arranque de workers empaquetados.
La última ejecución enfocada pasa 71 casos. La primera ejecución ampliada
encontró un ID de parametrización de 64 KiB que excedía el límite de entorno
de Windows; se corrigió el nombre del caso sin omitir la prueba de frame grande.

La primera suite integral de este bloque se interrumpió al detectar las vías
de creación nativa no cubiertas; no se cuenta como validación final. Se añadió
la regresión para v1/v2 y se regeneraron catálogo y referencias antes de repetir.
Quedan como continuación REF-P34-migration y la consolidación del estado global
de P34; REF-P50-session sigue siendo necesaria para MCP. La revocación y la
confirmación locales no se extrapolan a la certificación de todos los paquetes
o plataformas.

### Verificación final de REF-P34-runtime — 21/10/2026


- **1.465 pruebas y 648 subpruebas correctas**, cero fallos/errores y una omisión
  POSIX en Windows: `test_partial_ipc_frame_cannot_bypass_activation_timeout`.
  Suite completa con heredadas y navegador Edge sin interfaz visible;
  duración 388,25 segundos. JUnit registra 2.114 casos contando subpruebas.
- **Cobertura combinada con ramas: 71,2457 %**, umbral de 60 % conservado.
  Cobertura de sentencias 74,8449 % y de ramas 60,4438 %.
- Ruff y formato correctos (515 archivos); Bandit sin hallazgos en el nivel
  exigido y `pip check` correcto. No cambian dependencias de producción.
- Catálogo regenerado y verificado: **1.552 puntos**. Referencias CLI/web,
  higiene y `git diff --check` correctos.
- **1.238 firmas públicas previas conservadas**, ninguna retirada/alterada,
  14 adiciones. `contracts.py`, `events.py`, `functions.py` y `extensions.py`
  conservan sus hashes iniciales; no se reescriben IDs públicos. Las regresiones
  de contratos, permisos, confianza, registros y extensiones complementan
  este cotejo estático.
- Ejecutable Windows de comprobación recompilado con las fuentes finales:
  `--version`, instalación y activación explícitas de un LCP aislado de prueba,
  callback RPC real, revocación y rechazo posterior del comando. Datos y
  permisos aislados en `.tool-reports`, sin instalar ni alterar plugins reales.
  La verificación no equivale a compilar/certificar los siete instalables,
  Linux ni una nueva distribución estable.

Comando integral reproducible (PowerShell):

```powershell
$env:COVERAGE_FILE='.tool-reports/p34-verified.coverage'
.venv/Scripts/python.exe -m coverage json -o .tool-reports/p34-verified-coverage.json --fail-under=60
```

Evidencias locales ignoradas: `p34-verified.log`, `p34-verified.xml`,
`p34-verified-coverage.json`, `p34-contracts.json`, `p34-final-regressions.log`,
`p34-final-bandit.log`, `p34-frozen-build-final.log` y `p34-frozen-smoke.json`,
todas en `.tool-reports/`. La suite final terminó con código 0; no se han
repetido ni ocultado fallos de esa ejecución.

REF-P34-runtime queda completada en su alcance de infraestructura. Desbloquea
la adaptación explícita REF-P34-migration; P34 conserva la adopción de los
paquetes y la consolidación del estado entre propietarios. P40/P42 siguen sin
editor oficial y REF-P50-session sigue pendiente. Siguiente tarea disponible:
**REF-P84-save-modes**, seguida de REF-P69-settings. No se ha publicado una
versión estable ni se atribuyen a estas fuentes los resultados históricos de CI.

## Histórico del corte anterior — 21/10/2026


- **1.410 pruebas y 648 subpruebas correctas**, cero fallos y una omisión:
  `test_partial_ipc_frame_cannot_bypass_activation_timeout`, específica de pipes
  POSIX. Duración: 360,47 segundos. JUnit registra 2.059 casos contando subpruebas.
- **Cobertura con ramas: 71,1913 %**, umbral conservado del 60 %.
- Ruff y formato correctos (511 archivos); Bandit sin hallazgos en el nivel
  exigido, `pip check` correcto y `pip-audit` sin vulnerabilidades conocidas.
- Catálogo actualizado: 1.494 puntos; referencias CLI/web verificadas, sintaxis
  JavaScript/PowerShell, higiene y `git diff --check` correctos.
- Se conservan las 1.225 firmas cotejadas con el inicio del ciclo; 13 adiciones,
  ninguna firma retirada o alterada. Las pruebas de permisos, contexto,
  contratos y VLF complementan este cotejo estático.


REF-P84 desbloqueó la persistencia de P84 y la comprobación de P85; P79 permitió
verificar el cierre con guardado P80. La base física histórica se conserva y
solo se importa mediante acción explícita; no se han migrado datos del usuario.
P70/P73 compilan como comprobación estructural, pendiente distribución completa
y prueba nativa. La lista vigente de desarrollo y bloqueos está al principio de
[BACKLOG.md](BACKLOG.md): REF-P34-runtime, REF-P84-save-modes, REF-P69-settings,
REF-P47-interface, REF-P50-session, P71/P72, firmas oficiales y certificaciones.
No se ha integrado, publicado ni instalado una nueva versión estable. Las
ejecuciones de GitHub citadas más abajo corresponden a sus commits indicados,
no a estas modificaciones locales.

## Histórico inicial — 15/10/2026

Evidencia de los 33 puntos de [BACKLOG.md](BACKLOG.md), sobre la versión de
desarrollo 0.3.3. «Verificado» identifica el alcance local indicado, con datos de
prueba aislados. No implica certificación de instalaciones ni plataformas no
ejecutadas. Los cambios permanecen en la rama de trabajo, sin publicación.

## Resultado por punto

| Punto | Resultado y alcance comprobado | Evidencia reproducible |
| --- | --- | --- |
| P01 | Corregido: Ctrl+S guarda SETTINGS y formularios de proyectos; POSIX desactiva IXON/IXOFF y restaura el TTY al salir. | `test_backlog_projects.py`, `test_tui.py` |
| P03 | Verificado: guardado activo/sin proyecto, atajo reasignado en gestores y con escaneo activo; los formularios guardan sus propios datos. Los modales de acceso/cierre conservan sus acciones locales. | `test_backlog_projects.py`, `test_tui.py` |
| P06 | Corregido: Configurar depende de campos disponibles, incluidos valores por defecto sin archivo guardado; se recalcula al cargar el catálogo. | `test_backlog_plugins.py`, `test_suite_browser.py` |
| P08 | Implementados los siete campos: nombre, descripción, autor, LAN, ubicación, empresa y responsable. Se mantienen UUID, inventario y hashes válidos. | `test_backlog_projects.py`, `test_settings_catalog.py` |
| P10 | Validación antes de escribir; cancelación de cambios requiere confirmación. Una revisión obsoleta o un fallo de disco conserva el VLF anterior. | `test_backlog_projects.py`, `test_suite_browser.py` |
| P11 | Catálogo e información se recargan tras operaciones; la edición de un proyecto no activo notifica al proyecto correcto sin cambiar las sesiones. | `test_project_catalog.py`, `test_backlog_projects.py`, `test_tui.py` |
| P16 | Flecha independiente → con fondo de tecla en Plugins. | `test_tui_render.py::RichTuiRendererTests::test_plugin_footer_styles_standalone_arrow_as_keycap` |
| P17 | Estilo común de flechas, funciones, Supr, Enter, Esc, Ctrl y Shift+Tab; pies actualizados para guardar y editar proyectos. | `test_tui_render.py`, `controllers.py`, `managers.py` |
| P18 | Conflictos y teclas reservadas rechazados sin escritura; None desactiva, reasignar el valor inicial persiste; Esc restaura la edición del campo. | `test_backlog_projects.py`, `test_settings.py`, `test_tui.py` |
| P19 | Visibilidad del botón y asignación del atajo se verifican por separado; ocultar no desactiva. | `test_settings.py`, `test_tui.py` |
| P20 | Atajos del gestor consumidos dentro del modal; crear/editar no se despachan como acciones de inventario. | `test_tui.py`, `test_backlog_projects.py` |
| P21 | Inicio/cancelación/fallo/final de escaneo, guardado con/sin cambios, recarga y errores recuperables quedan visibles. | `test_tui.py`, `test_backlog_projects.py` |
| P22 | Mensaje final junto al prompt; selección anterior de salida se limpia. Errores nuevos conservan origen y catálogo. | `test_tui.py`, `test_error_catalog.py`, `test_errors.py` |
| P23 | Salida retenida: 2.000 líneas; historial: 500 comandos. Ajuste al ancho y navegación de salida/historial verificados. | `test_backlog_projects.py`, `test_tui.py`, `test_tui_components.py` |
| P24 | Revisados componentes compartidos de overlays: bordes, pestaña seleccionada, separación, ancho Unicode y fondos. Es verificación automatizada del renderizador; no una revisión física de todas las terminales. | `test_tui_render.py`, `test_tui_components.py` |
| P25 | Tamaños 40×12, 80×24, 160×50 y 240×70; el formulario mantiene visible su último campo. | `test_backlog_projects.py`, `test_tui_components.py` |
| P26 | Cobertura del rectángulo modal, captura de fondo y limpieza al redimensionar; no se borra toda la pantalla en cada frame. El parpadeo perceptible depende del terminal. | `test_tui_render.py`, `test_tui_components.py` |
| P27 | Selección, edición activa, asterisco de cambios y controles deshabilitados usan los estilos comunes; confirmación antes de descartar. | `test_tui_components.py`, `test_backlog_projects.py`, `test_suite_browser.py` |
| P28 | Validada la corrección de interfaz que ya estaba en curso: listas de 50 elementos, búsqueda, scroll y barra accesible en 790×570, 660×460 y 375×650. | `test_suite_browser.py::test_suite_footer_stays_visible_when_lists_scroll` |
| P29 | Procesos simultáneos, exclusión de archivo, escrituras atómicas, instantáneas obsoletas y contexto de sesiones. | `test_file_transaction.py`, `test_coordination.py`, `test_audit_regressions.py`, `test_backlog_projects.py` |
| P31 | Catálogo regenerado, orígenes conservados, contratos de eventos/funciones sin renombrar y comunicación por proyecto. | `test_error_catalog.py`, `test_errors.py`, `test_plugins.py`, `test_coordination.py` |
| P32 | **Parcial**: Windows desde fuentes y seis ejecutables portable comprobados. Pendientes Windows instalado limpio, Linux ARM64 y sesión SSH real desde otro equipo. | Comandos abajo; `.github/workflows/release.yml` contiene la matriz de distribución |
| P33 | Hallazgos, reproducción, gravedad, correcciones y límites registrados en este documento. | Tabla siguiente |

## Hallazgos corregidos

| Gravedad | Reproducción / problema | Impacto y aceptación |
| --- | --- | --- |
| Alta | Editar metadatos desde dos ventanas y guardar la antigua después. | Evita pérdida silenciosa: revisión optimista rechaza el segundo guardado y conserva inventario/UUID. |
| Media | Ctrl+S en SETTINGS o en formulario de proyecto; terminal POSIX con IXON. | Antes no confirmaba el formulario o podía pausar la salida. Guarda el destino local y conserva/restaura los atributos TTY. |
| Media | Seleccionar y editar proyecto B desde una sesión cuyo activo es A. | Los observadores de B no recibían el aviso. Ahora se publica sobre B y A conserva su contexto. |
| Media | Cambiar continuamente de comandos con salidas grandes. | Retención acotada de historial y salida; conserva las entradas más recientes. |
| Baja | Plugin sin campos que ofrece Configurar. | Elimina paneles vacíos sin ocultar ajustes predeterminados disponibles. |
| Baja | Redimensionar un formulario largo o mostrar categorías con texto mal codificado. | Campo seleccionado visible, filas ajustadas al ancho y etiquetas corregidas. |

## Contratos y alcance

- Se conservan IDs públicos de cuatro segmentos, contratos de eventos y funciones,
  formatos VLF/LCP y rutas de importación. No se mueve ni renombra un contrato.
- `startup` es una ampliación aditiva del esquema de configuración. Los archivos
  previos mantienen CLI y ventana principal abierta. Se conservan aliases planos
  para consumidores existentes.
- La validación de editores, firmas y permisos no se relaja. Para activar el WOL
  distribuido sin firma aún hace falta publicar/obtener un LCP firmado por su editor.

## Ejecución reproducible


En Windows, desde el entorno `.venv` del proyecto:

```powershell
python -m coverage report --precision=2 --fail-under=60
python tests/portable_smoke.py RUTA_BUILD_AISLADO
python -m ruff check .
python -m ruff format --check .
python -m bandit -q -r src -ll -s B104
python tools/generate_error_catalog.py --check
python tools/generate_cli_reference.py --check
python tools/generate_web_reference.py --check
python tools/check_repository_hygiene.py
git diff --check
```

El smoke portable utiliza el marcador portable y datos exclusivos de su build.
Prueba los seis launchers, preferencia sin argumentos, prioridad de `--cli`,
dos aperturas simultáneas, restauración y cierre independiente. No instala el
programa ni publica los ejecutables generados.

La prueba de IPC parcialmente recibido es específica de pipes POSIX y se omite
en Windows; debe ejecutarse en Linux. La suite de acceso remoto cubre validación,
autorización y encaminamiento, pero no sustituye conectar por SSH desde otra
máquina ni verificar un instalador con servicios y permisos reales.

## Pendientes externos concretos

2. Linux ARM64: suite completa, prueba POSIX omitida aquí, paquete y terminal
   real. Este equipo no tiene una distribución WSL instalada ni un runner ARM64.
3. Acceso remoto: sesión SSH real, persistencia/cancelación y desconexión desde
   otro equipo autorizado; aquí solo se verifican sus regresiones locales.
4. Distribución de WOL: obtener/publicar el LCP firmado y su huella de editor;
   el arreglo de interfaz no convierte el paquete sin firma en uno autorizado.

## Revisión de backend de plugins — 16/10/2026 (P34, P40/P42)


### Hallazgos reproducidos y correcciones

Antes de corregir se ejecutaron 20 casos nuevos: los 20 fallaron y reprodujeron
los problemas descritos. Se amplió después la cobertura a concurrencia,
dependencias, reinstalación y recuperación.

| Gravedad | Problema confirmado | Corrección y efecto futuro |
| --- | --- | --- |
| Alta | `verify ID` devolvía válido sin leer los archivos; activar/recargar podía ejecutar código modificado después del descubrimiento. | Verificación del directorio, checksum y firma antes de publicar la instalación y antes de cargar código o extensiones. El contenido alterado queda bloqueado. |
| Alta | La firma se recuperaba del texto guardado en el registro; borrar o alterar `meta/signature` no invalidaba esa confianza. Los paquetes preinstalados firmados podían aparecer como `UNSIGNED`. | Verificación criptográfica Ed25519 de los bytes instalados y cotejo con la identidad previamente registrada. Descubrimiento recupera la firma real sin autorizar al editor automáticamente. |
| Alta | El arranque omitía permisos, compatibilidad y dependencias; una activación fallida podía dejar el runtime anterior funcionando. | Mismas precondiciones al activar y restaurar; descarga de módulos, procesos y registros al fallar. |
| Alta | Dos gestores podían sobrescribir cambios ajenos y restaurar permisos revocados. Autorizar un editor concurrentemente también podía deshacer una revocación. | Bloqueo de lectura/modificación/escritura, actualización por plugin y rechazo de revisiones antiguas antes de reemplazar o activar; transacción completa del almacén de editores. |
| Media | El orden de arranque dependía del nombre visible y se ignoraban versiones de dependencias. | Orden por dependencias, restricciones de versión, rechazo de ciclos y fallos; descarga de consumidores locales al desactivar su dependencia. |
| Media | Repetir activación, descubrir de nuevo o reinstalar perdía referencias al runtime anterior. | Activación idempotente y limpieza antes de redescubrir/reemplazar. |
| Alta | Un fallo de disco al persistir la activación dejaba el código cargado aunque la operación devolviese error. | Tanto activación manual como arranque descargan sus runtimes si no pueden guardar el estado; el registro anterior permanece intacto. |
| Media | El motivo de bloqueo no siempre persistía; la cuarentena desaparecía del catálogo tras otro reinicio. | Motivo de fallo persistente y conservación de la cuarentena visible, sin que su historial haga reaparecer plugins desinstalados. |
| Media | Registros corruptos se interpretaban como vacíos o causaban excepciones de estructura sin contexto. | Validación de esquema y tipos; error contextual sin sobrescribir el documento dañado. |

### Estado observado y límites

Lectura de los paquetes incluidos y del registro local de desarrollo: MAC
Vendor, mDNS/SSDP, Windows SMB y WOL usan `trusted`, carecen de firma y figuran
desactivados. El tema y Network Summary Example figuran activados y usan
`isolated`; el emulador de red también es `isolated` y figura desactivado.
Esta lectura no certifica el estado de otro directorio de datos o instalación.

El bloqueo de mDNS/SSDP y WOL mostrado en las capturas es correcto para los LCP
actuales. Las pruebas positivas firman paquetes con claves efímeras en carpetas
temporales, autorizan explícitamente al editor de prueba y verifican activación
y revocación. No sustituyen la entrega de paquetes firmados por el editor real.

P34 sigue parcial: falta notificar y aplicar inmediatamente las revocaciones
en otros procesos ya activos y actualizar sus vistas. La protección añadida
evita sobrescribir el estado nuevo y bloquea operaciones posteriores con copias
antiguas; no detiene por sí sola código `trusted` que ya esté ejecutándose en
otro proceso. La publicación de LCP oficiales y las plataformas de P32 siguen
pendientes. P40/P42 describen la misma incidencia, con alcance técnico y visual.

Se conservan métodos públicos, valores de `PluginState`, esquemas de registro 1,
formatos LCP/VLF e IDs de eventos/funciones del Core. La salida de `verify ID`
añade checksum y firma comprobados a sus campos anteriores. Las entradas de
dependencias existentes con `*` siguen siendo válidas. Un registro corrupto
ahora exige reparación explícita en lugar de activar valores por defecto.

### Validación de esta revisión


Comparación con HEAD: conservadas las **28 firmas públicas/estructuras** de
los tres módulos modificados y el catálogo de eventos del Core. Los comandos
reproducibles de suite/cobertura son los indicados en la sección anterior;
las regresiones específicas se ejecutan con:

```text
python -m pytest tests/test_plugin_security_review.py -q
```

Las **43 regresiones nuevas** pasan. Bandit con el perfil de release, Ruff lint,
referencias CLI/web, catálogo de errores (1.237 puntos) e higiene pasan. El
formato de los cuatro archivos Python de esta revisión también pasa.


## P43: carga de iconos en Windows — 16/10/2026


Se compilaron los seis ejecutables desde la copia aislada en `dist/p43-verified`.
Los seis responden correctamente a `--version`. LANCTL y LANIP abren ventanas
nativas con HICON desde fuentes y desde esos ejecutables, sin la excepción de
P43. Se generó `dist/p43-verified/LANCTL-0.3.3-p43-setup.exe`; no se ejecutó el
instalador ni se modificó la instalación del usuario. Los resultados y scripts
de diagnóstico locales están en `.tool-reports/p43/`, incluido
`full-suite-verified.xml`, `snapshot.json` y `contracts.json`.

Límite descubierto en la comprobación nativa: con datos nuevos el registro de
plugins contiene `{}` y el validador lo rechaza. Esto impide el bootstrap de
LANIP, incluso después de corregir el icono; queda registrado como **P44**.
La prueba empaquetada de P43 se repite con un registro de prueba explícitamente
válido (`schemaVersion: 1`, `plugins: {}`). No constituye una validación de
instalación limpia ni resuelve P44. No se alteraron datos reales del usuario.


## Integración de la plantilla de plugins — P44, 16/10/2026


También se comprobó el caso previo: con `registry.json` igual a `{}`, repetir
`ensure_data_layout()` conserva el archivo y el gestor sigue rechazándolo.
P44 permanece parcial hasta resolver explícitamente esa compatibilidad y
verificar el recorrido de arranque correspondiente. La compilación aislada
`dist/p43-verified` se generó antes del ajuste de la plantilla y no lo contiene.

Validación relacionada: **50 pruebas y 17 subpruebas aprobadas** al ejecutar
`tests/test_data_migration.py` y `tests/test_plugin_security_review.py`.

## P44: migración del registro vacío histórico — 16/10/2026

### Validación y planificación previas


### Cambio y efectos comprobados

`PluginManager._read_registry()` reconoce únicamente el objeto JSON vacío
histórico y lo sustituye por `{"schemaVersion": 1, "plugins": {}}`. La lectura y
migración comparten el lock de los escritores. Un documento ya versionado se
conserva sin reescritura; datos corruptos, tipos incorrectos y esquemas
desconocidos mantienen su rechazo. La migración no recupera permisos, confianza
de editor ni estado activo. Un fallo de escritura conserva el documento original
y el origen `LANCTL.Plugin.Registry.Load` con la excepción causante.

Archivos modificados en este ciclo:

- `src/lanctl/core/plugins/manager.py`: migración acotada en el lector privado.
- `tests/test_plugin_registry_migration.py`: 18 casos de regresión nuevos.
- `errorList.txt`: regenerado sobre el árbol actual, con 1.285 puntos.
- `docs/BACKLOG.md`: planificación, prioridades, dependencias y cierre de P44.
- `docs/BACKLOG-VERIFICATION.md`: este informe y sus límites.


### Verificación

- Antes del cambio: **6 fallos y 12 aprobados** en las regresiones de P44.
- Después: **87 pruebas y 17 subpruebas aprobadas** entre migración del registro,
  revisión de seguridad de plugins, migración de datos y pruebas de plugins.
  Incluyen idempotencia, documentos inválidos intactos, error de disco con causa,
  espera del escritor concurrente, conservación de su autorización y ausencia
  de ejecución de un plugin `trusted` instalado sin permisos.
- Arranque LANIP con datos nuevos y antiguos en procesos aislados: API real de
  bootstrap, sustituyendo únicamente la creación de la ventana en esas pruebas.
- Smoke nativo Windows adicional con registro `{}` y datos/secretos temporales:
  puente real, crear proyecto, editar dispositivo, grupos, guardar, cambiar,
  restaurar y cerrar correctamente. No se modifican datos del usuario.
- Los hashes de **418 archivos** de fuentes, pruebas, herramientas, recursos y
  empaquetado coinciden antes/después de la suite: no hubo cambios concurrentes.
- Comparación AST con HEAD: se conservan las **37 firmas de funciones/métodos**
  del gestor; el resto del módulo es idéntico salvo el cuerpo de `_read_registry`.
  Por tanto se conservan registro de eventos y contratos públicos existentes.
  También coinciden los **51 IDs y orígenes de error** del gestor, salvo líneas.
- Ruff lint global, Bandit con el perfil de release, referencias CLI/web,
  catálogo, higiene y `git diff --check`: aprobados. Formato de los dos archivos
  Python de P44: aprobado.

Reproducción de la suite en PowerShell:

```powershell
$env:COVERAGE_FILE='.tool-reports/p44/.coverage'
python -m coverage report --precision=4 --fail-under=60
```

Evidencia local: `.tool-reports/p44/full-suite.xml`, `full-suite.log`,
`coverage.xml`, `native-legacy.log`, `contracts.json`, `source-snapshot.json`,
`snapshot-check.json` y `format-check.json`. Son artefactos ignorados por Git.

### Dependencias y trabajo pendiente

**P44 queda completada en fuentes**, sustituyendo el estado parcial de la
sección anterior. Se pueden verificar P34/P32 con registros antiguos y queda
satisfecha la dependencia de arranque de P46/P47; sus otros requisitos siguen
vigentes. **La siguiente tarea es P34**, empezando por validar revocación entre
procesos, limpieza de consumidores, límites del runtime `trusted` y orden de
locks. No se implementó esa segunda tarea en este ciclo.


Los instaladores ya existentes no incorporan esta migración; quedan su
reconstrucción y las comprobaciones externas de P32. Tampoco se cierra P40/P42:
la distribución de LCP oficiales firmados requiere la identidad y los paquetes
autorizados del editor. El resto de pendientes conserva su orden y responsable
en el backlog. No se cambió la versión del programa ni se publicó una entrega.

## LANWIRE P55–P63 y CPD LANRACK P64–P65 — 17/10/2026


LANRACK permite crear/editar CPD con nombre, descripción y ubicación, trasladar
racks y eliminar salas conservando los armarios sin asignación o en otra sala.
Incluye vistas de salas, lista y detalle de rack/equipo, búsqueda y filtro CPD.
La extensión aditiva `cpdOrganization` lleva `schemaVersion: 1` dentro del mismo
inventario IDF; `data.location.cpd` contiene la pertenencia única del rack.
No hay duplicación de inventarios ni cambio de identidad de equipos o cables.
Las bases anteriores se leen sin CPD y se extienden en la primera escritura.
Lectura coherente y escritura atómica usan el lock común del almacén; la revisión
del documento rechaza actualizaciones obsoletas. Corrupción o versiones
incompatibles se conservan y se notifican con su origen.

### Comprobaciones de esta entrega

- 22 pruebas dirigidas aprobadas con navegador Edge: servicios reales y dos
  ventanas sobre la misma base temporal; creación de CPD desde LANRACK visible
  en LANWIRE, traslado de racks, conservación de equipos/puertos/cables,
  eliminación con y sin traslado, nombres duplicados con IDs distintos,
  actualización obsoleta rechazada y documento inválido sin sobrescritura.
- Topología real con siete racks, ciclo y enlaces paralelos; prueba adicional
  con 24 racks, tres CPD y 25 cables. Se comprueban recuentos, agrupación de
  enlaces, salidas de filtros, ausencia de solapamientos, contención de racks,
  anclaje de puertos tras zoom, 48 puertos sin scroll interno y ausencia de
  errores JavaScript. Cabecera/pie y ancho comprobados también a 960×650.
- Arranque/cierre nativo de LANWIRE y LANRACK aprobados con puente real y datos
  temporales, también tras el cambio de versión a 0.3.4-alpha.1.
- Ruff y formato de los archivos Python de este cambio, sintaxis JavaScript,
  higiene, referencias CLI/web y catálogo de 1.300 puntos comprobados.

La primera suite completa se cruzó con un cambio concurrente de versión:
1.074 pruebas aprobadas y dos fallos por comparar el 0.3.3 ya cargado con procesos
0.3.4-alpha.1 y con su referencia nueva. No se alteró la versión para ocultarlos;
se regeneraron las referencias y se repitió la suite con el árbol actualizado.
La reconstrucción y sus resultados finales se consignan a continuación.

Evidencia local ignorada: `tmp/cpd-browser-last.log`, `tmp/cpd-full-current.log`,
`tmp/cpd-build-current.log`, `tmp/cpd-lanwire-general.png` y `tmp/cpd-lanrack.png`.
Los escenarios no escanean redes ni modifican inventarios del usuario. El trazado
busca legibilidad y no garantiza un óptimo matemático global. La agrupación física
sigue en `physicalDatabase`, compartida por las dos interfaces; no se añade una
copia del inventario dentro del VLF.

Resultado de la repetición con versión coherente: **1.076 pruebas y 643
subpruebas aprobadas; una prueba POSIX omitida en Windows**, en 143,84 segundos.
El escenario adicional de 24 racks se ejecutó después junto con las regresiones
dirigidas: **22 aprobadas**, en 43,54 segundos. No se cambió código de ejecución
después de esa comprobación. Las referencias y la higiene permanecen correctas.

La comprobación de versiones de los ejecutables detectó que el empaquetado
incremental había retenido bytecode 0.3.3 en LANIP, aunque los recursos gráficos
ya coincidían. Esa entrega se descartó y se reconstruyó con caché limpia y
carpeta de trabajo nueva; se exige comprobar recursos y versión de los seis
binarios antes de considerar válida la entrega.

Verificación dirigida final: **22 aprobadas en 32,00 segundos** después del
ajuste de conservación de contexto al cambiar el filtro CPD. La regresión
adicional de volver de un CPD a la vista global recuperando la cámara también
pasó (24 racks, 3,80 segundos). Registros: `tmp/cpd-browser-delivery.log` y
`tmp/cpd-navigation-final.log`. Se reconstruyen los recursos finales desde
`build/cpd-final-alpha`; no se usa el instalador incremental descartado.


## P66: skins de equipos en LANRACK — 17/10/2026

Se añaden frentes SVG genéricos superpuestos a las unidades ocupadas: 30
plantillas y ajustes personalizados, RJ45/SFP, montaje rack o bandeja, servidores,
SAI, paneles, routers y tapas. El editor ofrece vista previa y guarda únicamente
`data.rackAppearance` (`schemaVersion: 1`). Los conectores dibujados sin registro
son representaciones; la apariencia no crea puertos ni altera cables. El modo
automático usa tipo y puertos reales, sin inventar telemetría del SAI. Las
preferencias de visibilidad y tamaño de U también tienen esquema local versionado.

Se comprueba que una skin 48 RJ45 + 4 SFP no cambia los 24 puertos originales del
equipo de prueba. Las alturas se validan contra los límites del rack y el espacio
ocupado; un servidor desde U5 de 2 U ocupa U5–U6. LANWIRE respeta esa ocupación al
trasladar equipos y reducir la altura del armario. Las filas libres y ocupadas
mantienen la misma altura por U; los frentes de varias U abarcan el espacio real.

Validación:

- Suite completa: **1.080 pruebas y 643 subpruebas aprobadas**, una prueba POSIX
  omitida en Windows, en 144,74 segundos.
- 25 pruebas dirigidas de skins, CPD y launchers aprobadas. Regresión gráfica
  final adicional: 3 aprobadas, incluyendo las 30 plantillas en vista previa,
  guardar y volver a leer desde LANWIRE, vista simple/gráfica, altura por U y
  tamaño ajustable con preferencias versionadas. Sin errores JavaScript.
- Guardado obsoleto, cantidades inválidas, altura fuera del armario y solapamiento
  rechazados, preservando el inventario anterior. Acceso de escritura restringido
  a LANRACK; se mantienen los servicios de inventario compartidos.
- Arranque y cierre nativo de LANRACK aprobados. Ruff/formato de Python, sintaxis
  JavaScript, higiene y catálogo de **1.310 puntos** comprobados.


### Aclaración P66: puertos decorativos — 17/10/2026


## Servicios, datos e instalación — AUDITOR, 17/10/2026


### Cambios y archivos

- **P54:** `core/official_links.py`, `bootstrap/lanctl.py`, Lua y referencias
  generadas. Opciones `-web/-github/-reference` y alias largos; URL completa
  legible en terminal y salida redirigida; únicamente destinos oficiales.
- **P49:** `apps/monitor/log_tui.py`, `log_stream.py`, `bootstrap/lanmon.py`.
  `lanmon logs --tui` y `open_log_window(tui=True)` usan el mismo lector
  incremental. Pausa de vista sin perder el seguimiento, historial acotado,
  navegación, filtro de texto y nivel. Lotes de hasta 1.000 líneas dejan los
  bytes restantes en disco para la siguiente consulta; se conserva UTF-8
  parcial, rotación y el seguimiento de texto existente.
- **P53:** `core/activity.py`. Almacén SQLite versionado, máximo 10.000
  mensajes por propietario, validación del emisor contra la sesión viva y
  filtros explícitos. `project=None` consulta todos los proyectos del usuario;
  `project=''` solo mensajes sin proyecto. `latest=True` entrega los últimos
  registros en orden ascendente; `after` permite seguimiento incremental.
  Las filas sobreviven al cierre del emisor. No se relaja el canal de
  coordinación de metadatos ni se reutilizan sus IDs públicos.
- **P52:** `core/diagnostics.py`, `apps/monitor/bug_reports.py`. Preparación
  pura con evidencia seleccionada, límites, origen/código/versiones y errores
  repetidos agrupados. Se filtran credenciales incluso al desactivar la
  anonimización de identidad; esta última oculta rutas, IP, MAC y correos.
  Exportación Markdown y URL de formulario, con nueva redacción tras editar
  el borrador. Sin inventario completo ni publicación automática. La revisión
  humana sigue siendo necesaria para datos privados no reconocibles por sus
  claves o patrones; no se afirma una anonimización universal.
- **P46:** selección persistente de plugins opcionales y conservación de permisos.
- **P47:** enumeración de NIC y selección explícita de origen en CLI mediante
  `core/network_interfaces.py` y `list --interface`.
- **P48:** `core/clink_integration.py`, `packaging/clink/*`, instalador,
  `packaging/portable/prepare.ps1`, README y `scripts/build-windows.ps1`.
  Distribución del Lua y registro/retirada de una carpeta mediante argumentos
  nativos. Instalación de registro con usuario normal; desinstalación elevada
  solo busca binarios en Program Files consultado en HKLM, sin usar PATH de
  usuario. Se conserva marcador por usuario/directorio. Clink registra rutas
  en el perfil del usuario según su [documentación](https://chrisant996.github.io/clink/clink.html#command-line-options).
  Inno no recupera siempre la identidad original y no admite ExecAsOriginalUser
  al desinstalar, según [su contrato](https://jrsoftware.org/ishelp/topic_isxfunc_execasoriginaluser.htm).
  Por ello otra cuenta administrativa no se presenta como limpieza completa
  del registro del propietario; se documenta retirada manual previa.

### Verificación de AUDITOR


Después de ajustar la fixture sintética de redacción para respetar la higiene
y cubrir la paleta base que anulaba presets: **20 pruebas adicionales pasan**
(preferencias/diagnósticos). No se modificó el detector de secretos.

Evidencia local no versionada:
`.tool-reports/auditor-20261017/focused.log`, `focused.xml` y `contracts.json`.
La prueba de actividad ejecuta un proceso Python separado, escribe con una
sesión real, la cierra y comprueba recepción y conservación desde el padre.
Las pruebas de actualizaciones no consultan la red y las de Clink no alteran
el registro real del equipo.

- Ruff global `check src tests`: correcto; formato de los 35 archivos Python
  propios revisados: correcto.
- Bandit `-q -r src -ll`: sin hallazgos de nivel exigido; conserva dos avisos
  previos de `nosec B104` sin incidencia coincidente.
- Referencias CLI/web actualizadas y comprobadas; catálogo de errores
  regenerado y comprobado (**1.388 puntos** al cierre de AUDITOR).
- Higiene correcta y `git diff --check` sin errores; Git solo advierte sobre
  normalización CRLF/LF de archivos compartidos.
- Comparación AST contra HEAD: **29 métodos existentes de PluginManager
  idénticos**, además de preservar los archivos públicos de contratos,
  eventos y funciones. Se añadieron interfaces/keywords compatibles; las
  nuevas restricciones de dimensiones responden expresamente al requisito.

### Dependencias abiertas y siguiente paso


P50 depende además de un contrato de snapshot vivo: enumeración por propietario,
selección explícita de sesión/proyecto, revisión solicitada/observada, estado
guardado frente a cambios en memoria y errores de sesión caducada o revisión
desfasada. El coordinador actual no ofrece ese snapshot y el VLF no lo sustituye.
El transporte/autenticación externos deben verificarse antes de exponerlo. El
preparador de P52 queda reutilizable sin introducir GitHub en ese futuro puente.

P40/P42 requieren firmas e identidad reales autorizadas. P47 no certifica
selección de interfaz hasta REF-P47-interface. P48 requiere CMD/Clink real y
resolver/probar los escenarios de usuario administrador distinto. P32 conserva
la matriz externa Windows limpio/Linux ARM64/SSH. Estos puntos no se marcan
completados ni se rebaja su prioridad.
## Segundo ciclo AUDITOR — 17/10/2026


### P34: revocación de accesos y ciclo de limpieza

Cambios en `core/plugins/authorization.py`, `manager.py`, `api.py` y
`core/plugin_storage.py`. Cada activación recibe una concesión distinta. Las
operaciones del API comprueban la autoridad persistida y el editor; referencias
antiguas de funciones, eventos, monitor y almacenes dejan de autorizar llamadas.
Los callbacks comprueban además la concesión al retornar. Un observador del
gestor global reconcilia cambios cada 0,5 s; las llamadas no esperan ese sondeo.
La corrupción de la autoridad retira accesos y conserva el archivo averiado.

Se retiran también los checks del monitor, los consumidores dependientes y los
runtimes aislados que han terminado. La limpieza externa se reserva bajo lock,
pero se ejecuta después de liberarlo y se espera como máximo 0,5 s por plugin.
Una limpieza pendiente impide activar la generación siguiente. `reload` espera
esa fase antes de reactivar. El método aditivo `runtime_status(id)` devuelve
esquema 1, `active`, `coreAccess`, `restartRequired`, `cleanupPending` y `execution`.

Pruebas: las tres regresiones principales fallaban antes del cambio. Las dieciséis
nuevas incluyen un segundo proceso, revocación de editor, referencias retenidas,
llamada en curso, limpieza colgada, carrera antes de arrancar la limpieza,
dependencias transitivas y terminación de un proceso aislado. El conjunto
ampliado de plugins pasó 119 pruebas en 42,56 s sobre las fuentes aplicadas.
Se añade un lock de inicialización global: ocho accesos simultáneos crean un
solo gestor y un solo observador (regresión específica aprobada).
La comparación AST conserva las firmas de 13 métodos públicos del gestor y
30 del API. Los contratos de eventos y funciones no se modifican.

Límite explícito: un plugin `trusted` ya cargado puede haber creado hilos y
efectos nativos fuera del API; no se garantiza su terminación ni se deshacen
efectos anteriores o de operaciones ya iniciadas. `restartRequired` persiste
durante la vida del gestor. P34/REF-P34-runtime siguen abiertos hasta disponer
del host de ejecución cancelable y RPC versionado, conservando el runtime
heredado como compatibilidad explícita. No se presenta esta mitigación como
aislamiento del SO.

### P47: inventario de interfaces y sondeo con origen

Cambios en `core/network_interfaces.py`, servicios
`lan_scanner.py`/`source_binding.py` y comando CLI `list.py`. La enumeración es
local, con máscara real; Windows incluye interfaces virtuales conectadas y
Linux consume `ip -j`. Se valida índice, dirección, prefijo y selección única.
El origen se vuelve a comprobar antes del escaneo: una interfaz desaparecida,
una dirección repetida o un CIDR ajeno no provocan fallback a otra ruta.

`list --interface ID_O_IPV4` conserva las invocaciones anteriores. Sin un
`--network` explícito usa la máscara de la interfaz; con rango explícito exige
que pertenezca a ella. Rechaza su combinación con un laboratorio activo.
Windows usa IcmpSendEcho2Ex y SendARP con dirección de origen; Linux pasa
interfaz y dirección a ping/arping. La caché ARP se consulta por interfaz.
Los límites de hosts siguen vigentes antes de sondear.

La modalidad seleccionada es ICMP/ARP: DNS y descubridores externos se omiten
con aviso porque todavía carecen del contrato de origen. No se afirma que
TCP, mDNS, SSDP, WSD o plugins estén vinculados. REF-P47-interface conserva ese
alcance restante y la certificación nativa con varias NIC/Linux. Enumeración
Windows real comprobada sin tráfico; conjunto de 132 pruebas y 10 subpruebas
aprobado en 3,18 s. Dieciséis regresiones nuevas cubren
validación, comandos/llamadas nativas, ausencia de fallback y confirmación.

Fuentes técnicas consultadas:
[Get-NetIPConfiguration](https://learn.microsoft.com/en-us/powershell/module/nettcpip/get-netipconfiguration),
[IcmpSendEcho2Ex](https://learn.microsoft.com/en-us/windows/win32/api/icmpapi/nf-icmpapi-icmpsendecho2ex),
[SendARP](https://learn.microsoft.com/en-us/windows/win32/api/iphlpapi/nf-iphlpapi-sendarp),
[implementación de ping de iputils](https://github.com/iputils/iputils/blob/master/ping/ping.c).

### Bloqueos y prioridades restantes

P40/P42: el usuario confirma que aún no existe editor oficial configurado.
Faltan identidad autorizada y artefactos LCP firmados; no se crea una identidad
oficial ficticia ni se desactiva la verificación. Las claves generadas por las
pruebas son efímeras y solo se usan en directorios temporales.

P50: el coordinador actual comparte metadatos y avisos, no un snapshot coherente
del estado de trabajo. `_SESSION_DEVICES` vive dentro de cada proceso; leer el
VLF desde un servidor externo perdería esos datos y cambios sin guardar.
Se antepone REF-P50-session: proveedor de snapshot del proceso propietario,
revisión, sesión/proyecto explícitos, caducidad/cierre y lista permitida de datos
sin credenciales. Impacto alto sobre sesión/inventario; no añadir transporte
externo que finja un estado vivo antes de ese contrato y REF-P34-runtime.

La documentación oficial confirma transportes STDIO y Streamable HTTP para
Codex; ChatGPT web no toma la configuración local de Codex. Para el transporte
remoto autenticado se requiere identidad de usuario y validación de permisos
por petición. No hay conexión externa certificada ni proveedor de identidad
del proyecto definido. Referencias:
[MCP y clientes](https://learn.chatgpt.com/docs/extend/mcp?surface=cli),
[autenticación de servidores MCP](https://developers.openai.com/plugins/build/auth).

P48 conserva la verificación real de Clink en CMD y el caso de desinstalación
con otra identidad. P32 conserva Windows limpio, Linux ARM64 y SSH remoto.
Las pruebas locales de fuentes no sustituyen esas certificaciones.

## Estabilización con evidencia de GitHub — 17/10/2026

Validación previa: se revisaron los workflows y los jobs/logs reales de las
últimas ejecuciones fallidas y correctas. Objetivo: corregir causas vigentes,
separar fallos de fixtures de fallos del producto y conservar los contratos.

| Trabajo | Archivos / dependencias | Riesgo e impacto | Resultado |
| --- | --- | --- | --- |
| Diagnóstico y plataforma | CI/Release; JUnit/logs y job Windows 3.10/3.11 | Medio; evidencia descargable tras un fallo, sin bajar cobertura Linux del 60 % | Definiciones preparadas; ejecución nueva remota pendiente de integración |
| Cabeceras HTTP | `apps/access/https_server.py`, `tests/test_http_session_headers.py` | Alto; impide valores de cookie/cabecera inyectados por adaptadores o MIME del sistema | Seis IDs malformados rechazados por HTTPS real; tres recursos conservan MIME seguro |
| Pruebas SSH | `tests/test_access.py`; claves Ed25519 efímeras del servidor de prueba | Medio; cliente rechaza servidores con una clave distinta | Dos `AutoAddPolicy` retiradas; pruebas de acceso pasan |
| Salidas de metadatos | `tests/test_lanaccess_manager.py`, `tests/test_hygiene_output.py` | Alto por sensibilidad del almacén; no cambia el contrato de salida | List/show/doctor/settings/protocol y diagnóstico TUI no imprimen contraseña; higiene no imprime el token detectado |
| Fuga real en alta de usuario remoto | `apps/ip/interfaces/cli/commands/access.py`, `tests/test_access_cli_output.py` | Alto; el `asdict` anterior imprimía `passwordHash` en stdout | Proyección explícita conserva metadatos y clave/tipo `passwordHash`, ahora vacía; `passwordConfigured` es aditivo. Pruebas con contraseña y SSH, autenticación persistida y campo privado futuro |
| Canal estable | `.github/workflows/release.yml`, regresión de distribución | Medio; el nombre «experimental» y `make_latest:false` eran incondicionales | Solo el canal experimental conserva esa etiqueta; estable tiene nombre propio y puede ser última versión |
| Herramientas P67/P68 | `pyproject.toml`; Python 3.10.11, Coverage 7.10.6/7.16.2, Ruff 0.17.0 | Medio; comparación sobre fuentes idénticas, sin relajar reglas | Ambas suites: 1.208 pruebas y 645 subpruebas correctas; cobertura idéntica 69,3568 %, umbral 60 % |


Se reprodujo el comportamiento anterior de cookies en el nuevo caso de prueba:
respondía 200 ante un identificador con CRLF; con el validador responde 400 y no
emite la cabecera inyectada ni la cookie. El contrato normal usa UUID y sigue
funcionando. La API pública de HTTPS y los IDs de eventos no se modifican.
Regresiones enfocadas: 59 pruebas de acceso/distribución/credenciales y otras
9 de salidas/higiene pasan. `pip-audit . --strict`: ninguna vulnerabilidad conocida.

### Resultados remotos comprobados

- [Seguridad PR 25](https://github.com/CctrGy/LANCTL/actions/runs/38596122454) y
  [seguridad PR 23](https://github.com/CctrGy/LANCTL/actions/runs/37421942821):
  fallaban repetidamente porque **Dependency graph estaba Off**. Se activó en
  el repositorio público y se relanzaron los jobs fallidos desde la sesión del
  propietario. Ambos intentos 2 finalizan correctamente. No se cambió el umbral
  `moderate`, no se deshabilitó el control ni se fusionaron las PR.
- Documentación contrastada:
  [revisión de dependencias de GitHub](https://docs.github.com/en/code-security/getting-started/quickstart-for-securing-your-repository)
  y [acción oficial](https://github.com/actions/dependency-review-action).

### Avisos CodeQL y límites de la comprobación

Se inventariaron los 13 avisos abiertos de `main`: 6/7/8/10/12/14/15/16/17/18
de salida de datos, 5/13 sobre `AutoAddPolicy` en pruebas y 9 sobre
`Content-Type`. El flujo completo de #18 identifica `secret_root()` como
origen sensible y termina mostrando **la ruta**, sin leer el secreto: falso
positivo comprobado. #7/#8/#15 muestran rutas; #14 muestra nombre de archivo y
clase del hallazgo, probado sin volcar el valor. Los listados del almacén usan
proyecciones explícitas de metadatos, verificadas con contraseñas centinela.

#9 deja de depender de MIME obtenido del sistema; 5/13 ahora usan host keys
conocidas. La revisión de las ramas del comando `access` detectó una
fuga real: `user add` serializaba el hash de contraseña. La regresión reproduce
el fallo anterior y verifica la proyección segura. El código de emparejamiento
solo se emite bajo su petición explícita.


Para evitar confundir el análisis incremental de la PR con el repositorio
completo, se ejecutó también
[CodeQL manual sobre la rama candidata](https://github.com/CctrGy/LANCTL/actions/runs/39069160510).
El análisis completo 1973841429 de `2b8494a` termina sin errores ni advertencias
del analizador, con 43 reglas y **10 resultados**: #6/#7/#10/#12/#14/#15/#16/#17/
#18/#19. Se revisaron sus orígenes: fecha `passwordRotatedAt`, rutas de
`secret_root`, IDs/metadatos de credenciales y etiquetas del detector de higiene.
#19 corresponde a la ruta del archivo de configuración, antes registrada como
#8 en `main`. Los dos hallazgos de host keys y el de cabecera HTTP no aparecen
en este análisis completo. Los diez resultados de metadatos siguen visibles;
no se han añadido exclusiones ni se han descartado alertas para obtener un verde.

El SARIF histórico confirma que #10/#12/#16/#17 siguen IDs públicos y campos
de metadatos desde el documento descifrado, no `password`; #14 sigue las
etiquetas de patrones del detector, no los tokens encontrados; #6/#7/#8/#15/#18
seguían rutas devueltas por `secret_root`. Las regresiones con secretos centinela
comprueban la separación. No se han descartado alertas remotamente: los 13 de
`main` conservan el estado correspondiente a su propio código hasta integración.

### Verificación final local y primer CI del candidato

Con Coverage 7.16.2 y navegador Edge: **1.212 pruebas, 645 subpruebas correctas**
en 185,61 s, una omisión POSIX en Windows y 21 heredadas excluidas por defecto.
Estas últimas se ejecutaron también explícitamente: **21/21 correctas** en
1,82 s. Total: **1.233 pruebas correctas**. Cobertura 69,4720 %, umbral 60 %.
Ruff/formato (484 archivos), catálogo (1.420 puntos), referencias e higiene
correctos. No cambian los archivos de contratos/IDs Core ni las firmas públicas
revisadas de acceso y HTTPS frente a `main` (`ccd728b`).

El primer [CI remoto](https://github.com/CctrGy/LANCTL/actions/runs/39068885619)
detectó un fallo de fixture exclusivo de Linux: la prueba simulaba Windows sin
proporcionar `subprocess.CREATE_NO_WINDOW`. Se corrige únicamente
`tests/test_network_interfaces.py`, manteniendo la implementación nativa. Sus
16 pruebas pasan también al eliminar esa constante del módulo local antes de
ejecutarlas; ahora se comprueba el flag Windows y el cero Linux. No requiere
recompilar los binarios. La validación remota posterior queda registrada al
terminar; no se equipara el resultado local a un CI Linux correcto.


Los jobs Windows 3.10 y 3.11 del segundo CI detectaron **seis expectativas de
rutas incorrectas** en `test_paths.py`, `test_icons.py` y
`test_physical_core_libraries.py`. El directorio temporal del runner usa
`RUNNER~1`, mientras que los servicios devuelven rutas canónicas con
`runneradmin`. Se reprodujeron los mismos seis fallos localmente mediante un
alias 8.3 real obtenido con `GetShortPathNameW`. Las expectativas ahora resuelven
la ruta esperada, conservando los componentes/nombres y el contrato existente;
**16/16 pruebas correctas** con el alias. Solo cambian pruebas, sin modificar
servicios ni invalidar los binarios compilados. La matriz Windows se repite
sobre la corrección; no se normaliza el entorno del runner para ocultar el caso.


### P48: comprobación nativa y corrección de registro repetido

Se usa el ZIP oficial de [Clink 1.9.34](https://github.com/chrisant996/clink/releases/tag/v1.9.34),
contrastado con su SHA-256 publicado, en `.tool-reports/clink-native/`, sin
instalar autorun ni modificar PATH/perfil de forma permanente. CMD con Clink
completa `--version` para los seis launchers y el contexto `lanctl ip history`.

La prueba real detectó que `installscripts` devuelve 1 para una carpeta ya
registrada; `uninstallscripts` hace lo mismo si ya fue retirada. El adaptador
trataba esos casos como fallos. Se corrige `core/clink_integration.py`: ante
código 1 comprueba el listado real y exige coincidencia exacta normalizada de
la carpeta y el estado solicitado. No acepta prefijos ni un listado fallido.
Conserva bloqueo, propietario, protección ante elevación, plazo y origen de
errores; no cambia la API pública. Riesgo medio, sin impacto en Linux.

Las regresiones reproducen tres fallos anteriores; después pasan 22 pruebas
y seis subpruebas enfocadas. Con Clink real pasan registro, repetición, retirada,
repetición de retirada y retirada previa por otra herramienta. El registro
original del usuario se comprueba y restaura exactamente; los marcadores de
prueba permanecen en un directorio aislado. P48 solo conserva la comprobación
de desinstalación elevada por otra cuenta. No se atribuye esa certificación a
la prueba del usuario normal.


La regresión adicional de codificación reproduce el fallo con salida UTF-8 y
CP1252 como codificación predeterminada de Windows. Se declara UTF-8 en las
dos llamadas Clink. La prueba pasa tras fallar antes; Clink 1.9.34 real confirma
registro repetido y retirada de una ruta con espacios y «é», restaurando el
registro original. La suite completa anterior a este último ajuste pasó
1.241 pruebas, 645 subpruebas y una omisión, con cobertura 69,8801 %.

### P71.4: validación y plan de cuenta inicial en Setup


- Objetivo: ofrecer un asistente local para la primera cuenta administrativa
  LANACCESS del servicio; preservar todas las cuentas de una actualización.
- Riesgo alto: confundir el perfil de quien acepta UAC con el almacén del
  servicio o filtrar secretos por argv/logs. La ruta procede de Windows y se
  rechazan redirecciones/configuraciones personalizadas incompatibles.
- Contrato: comando aditivo `lanaccess remote-setup`; puente local limitado a
  estado, creación inicial y cierre. Contraseña/confirmación solo en memoria;
  hash Scrypt mediante el servicio existente; ninguna contraseña predeterminada.
- Impacto: no modifica autenticación ni cuentas existentes, no abre listeners,
  no habilita SSH/HTTPS ni toca firewall. La creación concurrente se serializa.
  Cancelación/silencioso permiten instalar sin configurar acceso remoto.


La implementación de P71.4 pasa las regresiones de permisos del SO, longitud y
confirmación de contraseña, creación concurrente, actualización sin reemplazar
cuentas, migración heredada, corrupción, rutas redirigidas/personalizadas,
cancelación y redacción de errores. La integración Edge llama al servicio real
con un almacén temporal: crea la cuenta y verifica después su autenticación
Scrypt y rol administrativo, sin modificar cuentas reales ni abrir listeners.
Los errores de inicio se muestran dentro del asistente, también con consola
oculta. El recorrido humano completo bajo UAC se comprobará con el instalador
reconstruido; no se da por verificado por la prueba de navegador.

La inspección final contrasta 89 firmas públicas con `main` (`ccd728b`) y, para
el adaptador Clink añadido después, con el checkpoint `581c5a3`: no se elimina
ni cambia ninguna. `AccessManager.__init__/list/delete` siguen disponibles con
las mismas firmas por herencia de `CredentialService`. Los tres archivos de
contratos/IDs Core permanecen idénticos. `remote-setup` es un comando aditivo;
se regeneran CLI, Clink y referencia web. La redacción de `passwordHash` en la
salida CLI es el cambio de seguridad intencionado ya descrito, manteniendo la
clave JSON y añadiendo `passwordConfigured`.

### Corte final local con P45, P48 y P71.4

Suite completa, incluidas las pruebas heredadas y navegador Edge:
**1.269 pruebas y 645 subpruebas correctas**, una omisión POSIX en Windows,
196,59 s. Cobertura de ramas/líneas combinada **69,9154 %**, umbral 60 %.
Ruff/formato: 490 archivos; Bandit con el mismo nivel `-ll` de CI, pip check,
pip-audit, compileall, catálogo (1.434 puntos), referencias CLI/web, higiene y
`git diff --check` correctos. Se congela este código para reconstrucción local
y CI/distribución de la PR 26; sus resultados remotos se añaden por commit.

El candidato `3a02230` supera el job Linux de
[CI 39070877629](https://github.com/CctrGy/LANCTL/actions/runs/39070877629):
1.195 pruebas, 54 omisiones de plataforma/navegador y 21 heredadas excluidas
por la configuración ordinaria; estas últimas sí están incluidas en la suite
local completa. Cobertura Linux 68,4067 %. Ruff, referencias, catálogo, Bandit,
higiene y dependencias pasan en el runner.

El análisis CodeQL completo de la rama,
[39070884827](https://github.com/CctrGy/LANCTL/actions/runs/39070884827), produce
el análisis 1973896053 sobre `3a02230`, 43 reglas, sin errores ni advertencias
del motor. Conserva exactamente los diez resultados previamente inspeccionados
sobre rutas, fechas y metadatos; no incorpora resultados nuevos con P48/P71.4.
No se han silenciado ni descartado alertas en GitHub. Esto no declara cerradas
las alertas de `main` antes de integrar la corrección y analizar esa rama.

La matriz completa de CI 39070877629 termina correctamente para `3a02230`:
Linux y Windows Python 3.10/3.11. Las regresiones de navegador están habilitadas
en ambos jobs Windows, incluidas las del asistente de cuenta remota.


### Cierre de verificación del candidato 7a60daa

- [CI 39071429147](https://github.com/CctrGy/LANCTL/actions/runs/39071429147):
  **correcto** para Linux y Windows Python 3.10/3.11. Cada job Windows pasa
  1.249 pruebas y 645 subpruebas; una omisión y 21 heredadas excluidas por su
  configuración, ya incluidas en las 1.270 de la suite local.
- [Seguridad de la PR](https://github.com/CctrGy/LANCTL/actions/runs/39071428973)
  y [análisis completo](https://github.com/CctrGy/LANCTL/actions/runs/39071435601):
  **correctos**, sin nuevas alertas respecto al análisis inspeccionado.
- Los artefactos quedan guardados en ese workflow. `release` se omite por ser
  una ejecución manual; no se publica una versión ni se mueve una rama estable.
  No hay certificado Authenticode configurado: los paquetes llevan checksums,
  pero no se presentan como firmados.

La [PR 26](https://github.com/CctrGy/LANCTL/pull/26) permanece en borrador con el
código y la evidencia actualizados. El backlog local conserva el cierre de la
verificación y separa los límites pendientes: REF-P34-runtime (crítico), editor
oficial/firma P40/P42, varias NIC y acceso desde otra máquina, desinstalación
Clink con otra cuenta y revisión visual elevada de P71.4. El control local de
ventanas interrumpido por el usuario no se reanuda. P50 y las nuevas opciones
P69–P73 (salvo la cuenta inicial ya implementada) siguen su planificación.
La siguiente tarea técnica recomendada es REF-P34-runtime, previa a cerrar
P34 y a exponer operaciones mediante el puente P50. No se declara estable el
candidato `0.3.4-alpha.1` mientras permanezcan estos límites.


## P88 — Cambio global de proyecto y protección de vistas antiguas — 18/10/2026

La selección dejaba de propagarse porque cada proceso fijaba las rutas del
proyecto al iniciarse. Además, LANWIRE/LANRACK/LANACCESS conservaban servicios
ligados al almacén anterior. La configuración compartida pasa a ser la autoridad
entre operaciones; el heartbeat reconcilia incluso cambios sin evento. LANIP
actualiza selector e inventario en una respuesta coherente; los launchers
renuevan sus servicios y LANACCESS bloquea el almacén anterior.

Cada operación conserva una instantánea durante su ejecución. Los escaneos y
trabajos backend ya iniciados mantienen su proyecto original; las siguientes
operaciones interactivas usan el nuevo. Se limpian actividad y latencias al
cambiar de proyecto, incluso si se repiten identificadores de dispositivos.
Los formularios envían la identidad que se mostró con sus datos mediante el
sobre RPC aditivo `project_call`; se rechaza una edición antigua sin aplicarla
al proyecto nuevo ni borrar su borrador. No se expone un despachador arbitrario.

Guardar preferencias desde una instantánea antigua conserva la selección más
reciente y los campos que el usuario no modificó. Las actualizaciones mediante
el catálogo de configuración conservan el origen de su instantánea, y las
sustituciones explícitas de documentos siguen funcionando. La apertura detecta
una selección competidora antes de confirmar el cambio. Se mantienen las
protecciones existentes de proyectos inválidos y workspaces con cambios.


Pruebas añadidas/actualizadas en `tests/test_project_sync.py`,
`test_coordination.py`, `test_settings_catalog.py` y `test_backlog_projects.py`:
seis launchers en procesos separados, seis adaptadores vivos, formulario
obsoleto de LANRACK en Edge, renovación de almacenes, bloqueo del vault,
cambio fallido, datos sin guardar, escritores concurrentes y sesión backend.
Las pruebas finales de TUI y sincronización pasan: 116 casos y 19 subpruebas.
Se conservan las 201 firmas públicas revisadas frente a `7a60daa`; los archivos
de contratos, eventos y funciones de plugins son idénticos a esa referencia.
Ruff, formato, higiene, referencias CLI/web, catálogo de 1.439 puntos y
`git diff --check` correctos. Bandit no encuentra resultados medios/altos ni
errores de análisis.

P88 continúa abierta para la centralización visual del selector en LANCTL,
las barras coordinadas con P75 y la entrega compilada. Este cambio está en
fuentes locales: los instaladores y los resultados de GitHub del candidato
anterior no certifican esta modificación. No se ha publicado una versión
estable ni reanudado el control nativo de ventanas interrumpido por el usuario.

Verificación final sobre las fuentes actuales: **1.289 pruebas aprobadas,
645 subpruebas y una omitida** (POSIX en Windows), incluidos navegador Edge
sin ventanas visibles y casos legacy. Cobertura de líneas y ramas con los
parámetros de GitHub (`--branch --source=src`): **70.2655 %**, supera el
umbral existente del 60 % sin modificarlo. La primera salida de cobertura
que incluía plugins temporales se descartó; estos son los resultados de la
repetición completa con el alcance de fuentes correcto.

Evidencia local ignorada: `.tool-reports/project-sync-ci.log`,
`project-sync-ci.xml`, `project-sync-coverage.json`,
`project-sync-tui-final.log`, `project-sync-contracts.json` y
`project-sync-bandit.json`. No se reutilizan resultados remotos anteriores
como si correspondieran a este cambio. Quedan desbloqueadas la integración
visual P88/P75 y su posterior compilación; P74 y P76–P78 siguen requiriendo
su validación y evolución del modelo de elementos físicos.


## Plan de ejecución LANRACK — 18/10/2026


| Orden | Objetivo | Módulos y archivos principales | Dependencias | Riesgo e impacto |
|---|---|---|---|---|
| 5 | Verificar y actualizar referencias y backlog | Pruebas de regresión, suite, catálogos y documentación | Pasos anteriores | Medio: compatibilidad CLI y APIs públicas |

Decisión de esquema: `data.location.schemaVersion = 1`, con `rack`, `in_rack`,
`unit` y `tray`. Un dispositivo alojado guarda `tray` y usa `rack: null`,
`in_rack: false`, `unit: 0`; su rack/unidad efectivos se derivan de la bandeja.
Se conserva `rackAppearance.units` como única altura ocupada del equipo.
La migración es explícita al editar la ubicación: las lecturas antiguas no
reescriben el fichero; una asociación sin posición se muestra para revisión.
Los formatos IDF y VLF mantienen sus contratos. El almacén físico compartido
continúa en `physicalDatabase`; no se afirma que esté embebido en el VLF.


### Implementación y dependencias resueltas

- P74/P77: reglas puras en Core y validación en las transacciones de IDF;
  clasificación versionada, alturas enteras, capacidad y colisiones. Desbloquean
  P76/P78. Se conserva el import público de `rack.skins.appearance/span`.
- P76/P78: movimientos con revisión de inventario, destinos disponibles,
  dispositivos alojados sin reserva duplicada, rechazo de ciclos y de retirada
  de una bandeja/rack con contenido sin reubicar. Conversión explícita y atómica
  de bandejas dibujadas en el formato heredado. Desbloquean la edición P82.
- P82 (alcance LANRACK/LANWIRE): editor compartido de identidad, ubicación,
  puertos, conexiones y dimensiones; campos derivados y JSON siguen de lectura.
  Reflejo en ambas y representación/edición de ocupación en TUI. La revisión
  transversal de las restantes interfaces de P82 queda separada de este alcance.
- P66: se conservan dimensiones y catálogo de frentes; ocupación unificada hasta
  52 U, sin permitir recortar equipos al reducir el armario.


Conflicto estructural resuelto: el `layout` antiguo podía mantener un equipo en
su U anterior tras moverlo. La TUI usa ahora su ubicación real; los dibujos de
bandeja se convierten explícitamente, sin inventar identidades para dispositivos.


Se corrige también la actualización indiscriminada de `updated_at` al borrar un
registro físico: solo cambian las revisiones de los registros realmente afectados.
La regresión fuerza otra fecha para detectar el fallo sin depender del reloj.


Archivos de implementación de este bloque:


### Resultado final verificado — 18/10/2026

- Cobertura con `coverage run --branch --source=src`: **70,5093 %** combinada de
  líneas y ramas (74,1475 % de sentencias; 59,5925 % de ramas), supera el umbral
  existente del 60 % sin modificarlo.
- **283 firmas públicas conservadas**, sin firmas retiradas o cambiadas, frente a
  `7a60daac7ed4239d9202bd6a4b424a699fcd3a67`; se comprueban también los imports
  compatibles de las funciones trasladadas. Los archivos de contratos, eventos,
  funciones builtin y contratos UI de plugins del Core permanecen idénticos.
- Ruff y formato, sintaxis JavaScript, higiene, referencias CLI/web,
  `git diff --check` y catálogo de errores correctos; **1.467 puntos catalogados**.
  Bandit: cero hallazgos de gravedad media/alta y cero errores de análisis.


## P81 · Validación y plan — 20/10/2026


- Dependencias directas: composición de `render`, detalle físico compartido y
  `rack-dimensions.js`. Indirectas: editor de bandejas, refresco de proyecto y
  estilos globales. Se conservarán los adaptadores y las acciones de edición.
- Riesgo **Medio**: altura disponible, solapamientos, frentes multi-U y controles
  en ventanas pequeñas. El ajuste tendrá un mínimo legible y desplazamiento
  vertical cuando todas las unidades no quepan; no alterará datos del inventario.
- Orden: cabecera compacta y navegación; escala automática sin deslizador;
  regresiones de redimensionado, preferencias anteriores y edición; suite
  completa y controles del repositorio; actualización del backlog.


### Implementación y regresiones P81

- Cabecera compacta con nombre, ocupación y navegación visible al desplazarse;
  la descripción completa permanece en la ficha. Retirado «Abrir LANWIRE»,
  conservados los controles de actualización, altas, dimensiones y edición.
- La preferencia anterior de vista simple/frentes sigue siendo válida. El
  tamaño manual anterior se ignora y deja de guardarse.
- Nueve pruebas relacionadas pasan en Edge sin ventanas visibles. Después de
  fijar la cabecera se repiten las cuatro regresiones nuevas, también correctas:
  racks de 4/18/52 U, ventanas 800×600, 850×700, 1440×1000 y 1920×1080,
  extremos accesibles, varias U, vistas simple/frentes, datos sin cambios y
  edición con foco y valores pendientes conservados.
- Revisión visual local de `.tool-reports/p81-rack-small.png`, a 800×600:
  cabecera y controles accesibles, inventario desplazable y pie visible.

La simplificación elimina la dependencia del deslizador de P66. La revisión
transversal P82 requiere delimitar qué datos son editables en cada launcher y
coordinar sus ajustes con P69; no queda resuelta por la presentación del rack.

Hallazgo adicional registrado como P89: el editor de frentes conserva un máximo
de 8 U y una previsualización recortada a 8, frente a las 52 U válidas en Core.
Una reproducción independiente en Edge con inventario temporal confirma que
un equipo de 12 U abre con `value=12`, `max=8`, `rangeOverflow=true`.
Se antepone su corrección a la ampliación P82 porque afecta a datos existentes
válidos. Riesgo Medio; no es un cambio del esquema ni de la arquitectura.

### Cierre verificado P81

Suite completa con Edge y pruebas históricas: **1.317 pruebas y 645
subpruebas correctas, una omisión POSIX en Windows**, en 245,10 s. Cobertura
combinada **70,5093 %**, sobre el umbral sin cambios del 60 %.
Ruff, formato de 496 archivos, sintaxis JS, higiene, referencias CLI/web,
catálogo de 1.467 errores y `git diff --check` correctos. Bandit sin hallazgos
medios/altos ni errores. Comparación AST frente a `7a60daa`: 260 funciones/métodos
públicos y 13 constructores conservados; tres imports compatibles y archivos
de contratos Core sin cambios. Evidencias: `.tool-reports/p81-verified.log`,
`p81-verified.xml`, `p81-verified.coverage`, `p81-coverage.json`,
`p81-contracts.json` y `p81-bandit.json`.

### P89 · Validación y plan


### Implementación P89


Pruebas relacionadas P81/P89 y ubicación compartida: **29 correctas** en
17,12 s (`.tool-reports/p89-targeted.log`). Los controles de formato, higiene,
referencias y catálogo siguen correctos.

### Resultado final combinado P81/P89 — 20/10/2026

- Omisión: `test_partial_ipc_frame_cannot_bypass_activation_timeout`,
  «framing parcial de pipes POSIX», no aplicable a este host Windows.
- Cobertura combinada: **70,5093 %**, umbral del 60 % conservado.
- Ruff, formato (496 archivos), sintaxis JavaScript, higiene, referencias
  CLI/web, catálogo de 1.467 errores y `git diff --check` correctos.
  Bandit: cero hallazgos medios/altos y cero errores.
- Evidencia final: `.tool-reports/p81-p89-final.log`, `p81-p89-final.xml`,
  `p81-p89-final.coverage`, `p81-p89-final-coverage.json` y
  `p81-p89-final-coverage.txt`. Sustituye los resultados intermedios para
  evaluar el estado combinado.

P81 y P89 quedan completados en fuentes. Siguiente tarea: validar y acotar P82
fuera de las vistas físicas, coordinando el ámbito de ajustes con P69.
Siguen pendientes CI de GitHub y reconstrucción/validación de instaladores;
este bloque no resuelve los bloqueos de plugins/firma ni declara una versión
estable. No se han actualizado los ejecutables instalados.

## P82 · Validación y plan — 20/10/2026


| Orden | Objetivo y archivos | Dependencias | Riesgo e impacto |
|---|---|---|---|
| 4 | Verificación transversal y backlog | Servicios reales, pruebas de navegador y suite completa | Medio: cancelación, guardado/reapertura, reflejo entre vistas y permisos remotos |

La extracción previa resuelve el acoplamiento de la edición a DesktopApi antes
de incorporarla a otra vista. No se traslada ni se elimina ninguna API pública.
Las nuevas operaciones serán aditivas, restringidas al launcher correspondiente
y al proyecto mostrado.

Matriz de alcance: LANRACK/LANWIRE ya tienen editor físico; LANIP tiene ficha de
datos y grupos; LANCTL tiene metadatos del proyecto y ajustes declarados de
plugins. LANACCESS carece de edición desde la ficha y exige reintroducir el
secreto incluso para cambiar usuario. LANMON muestra identidad/grupos sin editor.
Métricas, muestras, eventos, registros, JSON interno y recursos descubiertos de
plugins permanecen de lectura, salvo acciones expresamente declaradas.
Las CLI/TUI existentes de inventario y credenciales ya tienen comandos de
edición; la TUI de LANMON es una consola de eventos de lectura.

### Implementación y verificación relacionada P82

- REF-P82-inventario completado: `core/inventory_editing.py` centraliza la
  edición y revisión ya usadas por LANIP. `DesktopApi` mantiene firma, historial,
  revisión y respuesta; `GroupDatabase` conserva validación y transacción.
- LANMON incorpora ficha de nombre, alias, descripción, IP y pertenencia a
  grupos existentes. Rechaza campos internos, revisiones obsoletas y operaciones
  sobre grupos protegidos. Las observaciones y los datos del monitor conservan
  su condición de lectura; abrir la ficha no inicia sondeos.
- LANACCESS edita el usuario de la identidad existente conservando el secreto.
  La rotación exige contraseña y confirmación explícitas. El token de revisión
  se calcula sobre el cifrado; no se envía el secreto actual al navegador.
  Se mantienen bloqueo, identidad, enlace al inventario y métodos anteriores.
- **82 pruebas relacionadas correctas**, en 32,04 s:
  `.tool-reports/p82-targeted.log`. Incluyen servicios reales y navegador,
  edición LANMON↔LANIP, rechazo de escrituras parciales, dos editores simultáneos,
  guardado/reapertura del proyecto, grupos protegidos, bloqueo y rotación de
  credenciales, permisos remotos, cancelación, filtros, proyecto obsoleto y
  respuesta tardía después de cerrar la ficha.
- Revisión visual en Edge sin ventanas nativas: fichas de credencial y grupos
  legibles, sin secretos guardados ni campos internos editables. Evidencias
  `.tool-reports/p82-credential.png` y `p82-monitor-groups.png`.
- La primera suite completa detectó un doble de prueba antiguo que no ofrecía
  `monitor_device`: 1.343 pruebas correctas y un fallo en
  `test_real_launcher_views_and_action_arguments`. Se actualiza su respuesta
  simulada y se comprueban identidad, campos cargados y ausencia de diálogo de
  error, conservando las comprobaciones previas. El informe original queda en
  `.tool-reports/p82-first-suite.{log,xml}`; el cierre exige repetir la suite.

P69 conserva su alcance de preferencias y permisos de configuración. No bloquea
estas fichas de datos; el inventario y los permisos ya existen. P84/P85 pueden
reutilizar los editores compartidos, pero requieren sus propias validaciones de
altas y de interacción. La siguiente tarea visual disponible sigue siendo P83;
este cambio no declara una versión estable ni actualiza ejecutables instalados.

### Cierre verificado P82 — 20/10/2026

- Repetición focalizada tras actualizar el doble antiguo: **25 pruebas
  correctas**, 19,39 s (`.tool-reports/p82-browser-recheck.log`).
- Cobertura combinada **70,6906 %**; umbral del **60 %** conservado.
- Comparación AST con el árbol de trabajo anterior a P82: **1.292 firmas
  públicas** en **283 archivos**, sin cambios, eliminaciones ni archivos
  ausentes. Archivos de contratos, eventos, tareas del Core y permisos remotos
  sin cambios respecto a HEAD. Nuevas operaciones aditivas; sin cambios de
  parsers, IDs públicos o formatos persistentes.
- Ruff y formato de **499 archivos**, sintaxis de **20 scripts JavaScript**,
  compilación Python, dependencias instaladas, higiene, referencias CLI/web,
  catálogo de **1.476 errores** y `git diff --check` correctos. Bandit sin
  hallazgos medios/altos ni errores.
- Evidencias finales: `.tool-reports/p82-final.log`, `p82-final.xml`,
  `p82-final.coverage`, `p82-final-coverage.json`, `p82-final-coverage.txt`,
  `p82-contracts.json` y `p82-bandit.json`. Estos resultados sustituyen al primer
  intento para evaluar el estado final.

P82 y REF-P82-inventario completados en fuentes. Se actualiza el backlog:
P83 es la siguiente tarea visual disponible; P84/P85 pueden reutilizar la edición
compartida. P69 y los bloqueos de runtime/editor oficial conservan su alcance.
No se han generado ni instalado compilados ni ejecutado CI remoto sobre este
árbol; esa entrega sigue pendiente, al igual que la validación de Linux.

## P83 · Validación y plan — 21/10/2026


| Orden | Objetivo y archivos | Dependencias | Riesgo e impacto |
|---|---|---|---|
| 3 | Verificar los seis launchers, arranques directos, refresco y pies adaptables; fechas de registros y eventos | LANCTL usa `suite.html`; LANIP usa `index.html`; servicios y navegación existentes P53/P75/P88 | Bajo: no cambiar permisos, contratos, datos ni relojes internos |
| 4 | Documentación y cierre P83 | Pruebas relacionadas, suite completa y controles del repositorio | Bajo: distinguir fuentes verificadas de entrega compilada |

LANCTL y LANIP ya carecen de reloj en el pie. Las marcas de tiempo de actividad,
incidencias, muestras y registros son datos de diagnóstico y se conservan.
No se modifican temporizadores del Core, parsers ni operaciones públicas.

### Implementación y pruebas relacionadas P83

- Se retira el elemento de reloj del pie de `launcher.html` y
  `launcher-prototypes.html`, y únicamente la asignación de hora actual en sus
  scripts. El refresco de datos de cinco segundos conserva su intervalo y
  guardas para no interrumpir formularios. No se modifican estilos ni navegación.
- LANCTL y LANIP ya cumplían la ausencia de reloj. Sus pies se verifican junto
  con los cuatro launchers que comparten plantilla, a 1440×900 y 800×600.
  LANIP conserva su desplazamiento vertical del documento en ventanas pequeñas.
- `tests/test_launcher_footers.py` añade ocho regresiones: seis aplicaciones
  con servicios reales, refresco posterior al antiguo intervalo del reloj,
  proyecto y accesos conservados; fechas de eventos, incidencias, actividad y
  logs, con persistencia intacta; cuatro arranques de los prototipos y horas de
  sus eventos ilustrativos conservadas.
- Reproducción previa: LANWIRE y el prototipo fallaban por encontrar el reloj
  en el pie (`.tool-reports/p83-before.log`). La validación ajusta dos supuestos
  del nuevo test: acceso por desplazamiento en LANIP y carga independiente de
  cada prototipo, sin introducir cambios adicionales de interfaz.
- **58 pruebas relacionadas correctas**, en **52,23 s**, incluidos arranques
  directos/enrutados, sincronización global de proyecto y controles compartidos.
  Evidencia: `.tool-reports/p83-targeted.log`.
- Comparación de **287 archivos**: todos los fuentes Python y los componentes
  de fechas de LANIP, LANCTL y registros de LANMON conservan sus bytes. No se
  modifican contratos, permisos, formatos persistentes ni puntos de error;
  el catálogo de **1.476 errores** sigue vigente. Evidencia:
  `.tool-reports/p83-contracts.json`.
- Capturas reproducibles de los seis pies:
  `.tool-reports/p83-{lanctl,lanip,lanwire,lanrack,lanaccess,lanmon}-footer.png`.
  La comprobación de sintaxis de los 20 scripts JavaScript, Ruff/formato de
  500 archivos, referencias CLI/web, higiene y diff pasa. Bandit sin hallazgos
  medios/altos ni errores.

P84 es la siguiente tarea de esta secuencia, con la edición P82 y la guarda P88
ya disponibles. La entrega compilada y la verificación remota siguen separadas.

La primera suite completa termina con 1.351 pruebas correctas y un falso
positivo en `test_error_event_redacts_secrets_embedded_in_messages_and_values`:
el UUID aleatorio de correlación contenía `abc`, igual que el secreto breve de
prueba. Mensaje y detalles estaban correctamente redactados. Se hace
determinista únicamente ese UUID en `tests/test_errors.py`, conservando todas
las aserciones sobre secretos y sin modificar el servicio de errores. Evidencia
original: `.tool-reports/p83-first-suite.{log,xml}`. Se repite la suite completa
antes del cierre; este resultado no se considera una verificación correcta.

### Cierre verificado P83 — 21/10/2026

- Pruebas de errores y pies tras fijar el UUID: **26 correctas**, 12,45 s
  (`.tool-reports/p83-security-recheck.log`).
- Cobertura combinada **70,6906 %**, idéntica a P82; se conserva el umbral del
  **60 %**. No se excluyen pruebas ni se rebajan comprobaciones.
- Ruff y formato de **500 archivos**, sintaxis de **20 scripts JavaScript**,
  referencias CLI/web, higiene y `git diff --check` correctos. El catálogo de
  **1.476 errores** sigue vigente; no se han modificado puntos de error del
  programa. Bandit: cero hallazgos medios/altos y cero errores.
- Revisión visual de los seis pies a 800×600, con proyecto y navegación
  conservados. La comparación de **287 archivos** confirma que todos los
  fuentes Python y los componentes de fechas examinados permanecen intactos.
- Evidencia final: `.tool-reports/p83-final.log`, `p83-final.xml`,
  `p83-final.coverage`, `p83-final-coverage.json`, `p83-final-coverage.txt`,
  `p83-contracts.json`, `p83-bandit.json` y las seis capturas del pie.

P83 completado en fuentes y backlog actualizado. Siguiente tarea visual: P84.
P69 y los bloqueos previos conservan su estado. No se han ejecutado CI remoto ni
compilación/instalación; estas fuentes requieren una entrega nueva y validación
de las plataformas de distribución antes de declarar una versión estable.

## P84 — validación y plan previo, 21/10/2026


| Orden | Módulos y archivos | Dependencias e impacto | Riesgo |
| --- | --- | --- | --- |


En la inspección inicial no se detectó el bloqueo de persistencia que reveló
después la prueba de reapertura descrita abajo. Los perfiles
existentes cubren switches, routers/OTG, ordenadores, servidores, bandejas,
paneles, tomas, cables y racks; no se introducen tipos de inventario nuevos.
El alta antigua de cable sin extremos sigue siendo válida. No cambian parsers,
formatos persistentes ni identificadores públicos del Core.

## REF-P84 — bloqueo estructural confirmado, 21/10/2026

**P84 no completado.** La ampliación de la interfaz se detiene por la regla
del usuario: ante un problema estructural importante, detener la tarea,
crear la refactorización previa y reordenar prioridades. Se retiran únicamente
los cambios parciales de producción y sus pruebas experimentales introducidos
en esta sesión, conservando todos los cambios anteriores del workspace.

La prueba real de guardado y cambio de proyecto muestra que:

1. `activate_project_workspace` cambia dispositivos y grupos lógicos, pero
   deja `physicalDatabase` apuntando a la misma base global. El pie indica
   Second y las vistas físicas siguen mostrando los datos de First.
2. Los hashes del workspace y la política de guardado no contemplan la base
   física. Crear un rack, cable conectado y CPD mantiene `dirty=False`.
3. `create_project`/`update_project` guardan el inventario lógico y conservan
   el documento de topología previo, pero no incorporan la base IDF activa.
   Guardar y reabrir con una ruta física nueva devuelve un inventario vacío.
   El archivo global original no se elimina: la pérdida es de persistencia
   y recuperación **a través del VLF**, no un borrado demostrado de ese archivo.

**Gravedad Alta.** Puede atribuir datos físicos al proyecto equivocado, permitir
ediciones sobre ese inventario compartido accidentalmente y ofrecer un VLF
que no restaura todos los datos visibles. Afecta LANWIRE y LANRACK, además de
los flujos CLI/TUI que utilizan las mismas rutas. P88 sí protege la identidad
de una operación, pero esa guarda no sustituye al aislamiento de su almacén.

### Plan previo de la dependencia

| Orden | Objetivo y archivos a revisar | Dependencias / impacto | Riesgo |
| --- | --- | --- | --- |
| 1 | Definir persistencia física compatible: `core/projects/vlf.py`, adaptador IDF y documentación del formato | Decidir una representación versionada que conserve todos los registros, metadatos y CPD; validar VLF antiguos, corruptos y de versiones posteriores | Alto |
| 2 | Aislar rutas/materialización: `core/projects/workspace.py`, configuración y rutas | Depende del formato; preservar la base histórica y no importarla automáticamente en proyectos sin identidad de origen; conservar constructores y APIs públicas | Alto |
| 3 | Incluir estado físico en guardado: `fingerprint.py`, `save_policy.py` | Depende del aislamiento; bloqueo coherente entre snapshot/escritura/verificación, cambios pendientes, backups y reapertura sin pérdida | Alto |
| 4 | Verificar clientes compartidos: adaptadores suite, LANWIRE/LANRACK, CLI/TUI y pruebas de proyecto | Reutilizar P88 y permisos existentes; concurrencia entre ventanas, formularios obsoletos, proyecto vacío y con datos | Medio |
| 5 | Retomar P84 y después P85 | Solo tras pasar los tres invariantes y suite completa; creación explícita de cable/rack/CPD y alta atómica de extremos | Medio |

No se ha implementado esta refactorización ni cambiado el formato VLF en esta
sesión. Las decisiones de migración y compatibilidad deben quedar concretadas
antes de modificar el almacenamiento. P69 y los bloqueos previos de plugins
mantienen su alcance; esta dependencia precede a nuevas altas visuales.

### Evidencia reproducible

`tests/test_physical_project_persistence.py` usa proyectos temporales y APIs
existentes, con rack, CPD, equipo y cable conectado reales. Sus tres invariantes
se reproducen con:

```text
.venv/Scripts/python.exe -m pytest -p no:cacheprovider tests/test_physical_project_persistence.py --runxfail -q
```

Resultado inicial: **3 fallos reproducidos**, en las comprobaciones de cambios
pendientes, aislamiento y recuperación. Evidencia:
`.tool-reports/p84-storage-reproduction.log`. Se registran como `xfail(strict=True)`
con una excepción exclusiva del invariante conocido: fallos de preparación o
de APIs no quedan ocultos por la marca. Una corrección hará fallar la suite por
`XPASS` hasta retirar la marca; los tres casos **no cuentan como pruebas correctas**.

Se confirma por SHA-256 que los **284 archivos Python de producción** conservan
sus bytes previos a P84 tras retirar el cambio parcial. No se cambian permisos,
RPC, parsers ni identidades públicas. Los resultados experimentales
`p84-before.log` y `p84-services.log` no acreditan una implementación entregada.

Las pruebas relacionadas pasan: **49 correctas y 3 fallos conocidos**, 18,70 s
(`.tool-reports/p84-targeted.log`). La reproducción explícita con `--runxfail`
confirma los tres fallos en 2,42 s. Ruff/formato de 501 archivos, catálogo de
1.476 errores, referencias CLI/web, higiene y diff correctos.

La primera suite completa obtiene 1.351 pruebas y 645 subpruebas correctas,
una omisión POSIX, tres fallos conocidos REF-P84 y un fallo inesperado en
`test_secret_input_uses_the_tui_prompt_and_never_echoes_characters`. Esa prueba
simulaba caracteres Windows pero consultaba el estado real de Control: el
retroceso se interpretaba como `CTRL_H` según el teclado del escritorio.
Se fija únicamente `windows_control_pressed=False` dentro de esa prueba,
conservando todas las aserciones de edición y ausencia de eco. No se modifica
el lector de secretos ni el comportamiento del programa.

Evidencia inicial: `.tool-reports/p84-first-suite.{log,xml,coverage}`.
Verificación TUI posterior: **83 pruebas y 19 subpruebas correctas**, 3 fallos
conocidos REF-P84, 3,28 s (`p84-tui-recheck.log`). Se repite la suite completa;
la primera ejecución no se considera una validación correcta.

### Cierre de la revisión P84 — 21/10/2026

- Cobertura combinada **70,6798 %**, umbral del 60 % conservado. Evidencia:
  `.tool-reports/p84-final.{log,xml,coverage}`, `p84-final-coverage.json` y
  `p84-final-coverage.txt`.
- Ruff y formato de **501 archivos**, catálogo de **1.476 errores**, referencias
  CLI/web, higiene y diff correctos. Comparación SHA-256 final: los **284
  archivos Python de producción** conservan sus bytes. Se verifican **1.225
  firmas públicas** sin diferencias (`p84-contracts.json`).


**Estado final: P84 bloqueado, no implementado. Siguiente tarea: REF-P84.**
Tras resolver y verificar esa dependencia se retoman las acciones de alta de
cables, racks y CPD en LANWIRE, seguidas por P85. No se ha compilado, instalado,
publicado ni ejecutado CI remoto, y no se declara una nueva versión estable.

## Reanudación del backlog — REF-P84, 21/10/2026


Plan concreto REF-P84 (riesgo Alto): añadir una entrada opcional versionada
`devices/physical.json` al VLF 1.0, manteniendo sus entradas obligatorias y APIs;
materializar `physical/idf.db` en cada workspace; incluir todo el documento IDF,
CPD y metadatos en huellas, locks, guardado y verificación posterior. VLF antiguos
sin entrada física abren un inventario vacío, sin adjudicarles la base global.
La base global histórica permanece intacta y su ruta se conserva para una
importación explícita. La migración no se ejecuta sobre datos reales durante
el desarrollo. Se pregunta al usuario por la preferencia de asociación.


La migración conservadora no importa automáticamente la base global. Su ruta
queda en `legacyPhysicalDatabase`; `project import-physical ARCHIVO.db` copia
solo a un proyecto vacío seleccionado explícitamente y deja el original intacto.
El comando se rechaza en remoto. CLI/web y Clink se actualizan para el comando
aditivo. Las firmas públicas existentes y el formato obligatorio VLF 1.0 se
conservan; `devices/physical.json` es una extensión opcional con esquema 1.

### Plan P85–P87 antes de modificar la topología


P84 pasa **28 pruebas** de servicios y navegador real (13,45 s): alta CPD/rack/
equipos/cable conectado, cancelación, edición CPD, feedback LANRACK y VLF reabierto;
ocho rechazos atómicos de extremos, contención por un puerto y guardas de launcher/
proyecto. Dos tests antiguos asumían base global al seleccionar un VLF: se
actualizan para exigir aislamiento y guardado antes del cambio, conservando
sus comprobaciones de edición/conexiones. Evidencia: `p84-creation.log`.
## P79/P80: validación y plan de corrección — 21/10/2026


## P70: validación y plan — 21/10/2026

P70 no depende de la reorganización completa P71. La selección `monitor`
solo pertenece a `monitor custom`; el motor no necesita cambios. Riesgo bajo:
modificar exclusivamente `packaging/inno/LANCTL.iss`, ampliar el texto e
incluir Standard. La explicación se ajustará al ancho y reservará su altura
medida para evitar solaparse con componentes o espacio en disco. Referencia
de API: https://jrsoftware.org/ishelp/topic_scriptclasses.htm (`TNewStaticText`,
`WordWrap`, `AdjustHeight`). Comprobar selección declarada y compilar con Inno;
la comprobación visual nativa sigue separada del chequeo de compilación.

## P73: validación y plan — 21/10/2026


## Resultado del ciclo y revisión de dependencias — 21/10/2026


La primera suite de este ciclo obtuvo 1.391 correctas, 648 subpruebas, una
omisión POSIX y dos expectativas antiguas: doble clic que navegaba al interior
y cambio de proyecto ignorando cambios físicos. Las pruebas se actualizan al
contrato pedido; la segunda incluso reutiliza el mismo ID en otro proyecto y
comprueba que el formulario viejo no cambia ninguno de los dos racks. Ambas
regresiones pasan. Un chequeo posterior detectó la referencia a la ruta física
omitida en README portable; restaurada su explicación, pasan las 15 pruebas de
distribución. No se omiten ni se marcan xfail estos casos.

Contratos: 1.225 firmas públicas anteriores conservadas, 13 firmas aditivas;
CLI y web regeneradas para `project import-physical`, catálogo 1.494 puntos.
Ruff/formato, sintaxis de todos los JS, Bandit, pip check e higiene correctos;
pip-audit no detecta vulnerabilidades. El cotejo de firmas no sustituye las
pruebas de comportamiento de permisos, proyecto compartido y formatos.


P69 detenido antes de alterar el guardado tras detectar acoplamiento entre
adaptadores y parser CLI: creada REF-P69-settings con plan, riesgo y pruebas
requeridas. P34/P40/P42/P47/P50 y P71/P72 conservan las dependencias explícitas
del resumen vigente del backlog. La próxima versión estable sigue pendiente.

Revisión final de P80: también se prueba un workspace en raíz personalizada y
un fallo del cierre nativo, que conserva la siguiente confirmación. 27 pruebas
de cierre/desktop pasan. Tras añadir ese punto de error se regeneraron de nuevo
catálogo y referencia web; las 22 comprobaciones de referencias/distribución
pasan. Se inicia la suite integral definitiva con esas fuentes congeladas.

La revisión de políticas físicas descubre una integración todavía pendiente:
CLI/TUI de LANWIRE/LANRACK guardan el workspace pero no llaman a SavePolicy.
Se registra REF-P84-save-modes (Alta) para resolverlo en un límite compartido
de mutación, sin introducir inversión de locks desde callbacks de escritura.
El guardado explícito VLF y el automático de las están comprobados; no se
extrapola esa garantía a todas las interfaces.

### Corrección de la responsabilidad del cierre P80

La revisión detectó una carrera adicional: después de que la resolviera
guardar o descartar, el `finally` de CLI podía ejecutar de nuevo el guardado
sobre un proyecto diferente seleccionado entretanto. Se interrumpió la tercera
ejecución integral para corregirlo; ese intento no cuenta como suite superada.
`apps/ip/interfaces/cli/main.py` deja el cierre a la cuando delega en ella,
pero mantiene la parada del temporizador. `desktop.py` no deja una respuesta
global pendiente para otra sesión. Se conservan los cierres CLI/TUI.


## Correcciones locales P90/P96/P101 — 26/10/2026



### P96: Nuevo grupo

El botón conserva su ID y manejador de creación; se traslada de la cabecera
a un grupo de acciones del dock inferior del inventario. Su habilitación ya
no depende de seleccionar un dispositivo; sí de no estar ocupado. Se conserva
su ocultación remota y la validación del formulario existente.

Comprobados en Chromium/Linux: una sola instancia del botón, activación por
teclado, creación con nombre y descripción, estado ocupado, modo remoto y
anchos de 390, 760, 960 y 1280 píxeles. Inspección visual a 960×640.

### P101: historial de terminal

Las consultas vacías no mutan el texto. Las actualizaciones añaden texto al
nodo existente para conservar selección; solo siguen automáticamente la salida
cuando la vista estaba al final. El panel recibe foco para desplazamiento con
teclado e incorpora «Ir al final». Conserva un máximo de 20.000 caracteres,
recorta preferentemente por líneas y compensa la altura eliminada para
mantener la posición del contenido retenido, incluidas líneas ajustadas.
El contenido que sale del límite no puede seguir consultándose en ese panel.

Comprobados en Chromium/Linux: rueda, teclado, consultas vacías, selección de
texto retenida, salida nueva mientras se lee historial, recorte con anclaje,
retorno explícito al final y seguimiento posterior. Inspección visual a 960×640.

### Validación relacionada

- Ruff sobre el Python modificado y las pruebas nuevas: correcto.
- Catálogo de errores regenerado y comprobado: 1623 puntos; conserva IDs y
  actualiza posiciones de origen. Higiene y `git diff --check`: correctos.
- Referencias CLI/web: los checks ya fallaban antes de estas correcciones.
  La generación con Python 3.14 cambia el formato de ayuda de argparse para
  alias; se conservaron los archivos originales para no introducir ese cambio
  de formato sin comprobar la matriz Python de CI. No se modificaron parsers.

## Correcciones locales P91/P93 — 26/10/2026

### P91: carpeta predeterminada de proyectos

Projects incorpora «Carpeta predeterminada…», con ruta efectiva seleccionable,
elección de carpeta mediante `select_project_directory` y restauración de la
ubicación automática. `SuiteApi.set_project_directory` valida carpeta existente,
lectura y escritura reales con archivo temporal; normaliza rutas relativas y
guarda únicamente `projectsDirectory` mediante `update_config`. No mueve archivos
ni cambia la selección del proyecto abierto. `project_defaults` añade
`configuredDirectory` para distinguir modo automático y personalizado.

Pruebas con configuración/datos temporales: elección y reapertura del adaptador,
ruta relativa, creación de VLF en el destino guardado, restauración sin modificar
el VLF abierto, rutas inválidas y fallo de escritura sin alterar configuración.
Prueba de navegador conectada a `SuiteApi` real, con el selector nativo simulado:
cancelación, elección, formulario de proyecto nuevo y restauración automática.
Inspección visual del diálogo a 960×640. Las pruebas existentes de rutas incluyen
Documentos redirigidos de Windows. **Falta interacción manual con el selector
nativo y verificación en un escritorio Windows**; no se certifica una entrega.

### P93: etiquetas de sesión de LANMON

`monitor_activity` conserva `sessions` como lista de IDs y añade
`sessionDetails`. `ActivityStore.session_metadata` obtiene el primer registro
conservado por sesión del propietario actual, fuera del límite de 500 filas de
la vista. Solo se añade `started` cuando lo aporta una sesión vigente del
coordinador; no se atribuye un inicio supuesto a las sesiones históricas.
No cambia el esquema de almacenamiento ni los identificadores públicos.

Ambos selectores usan fecha/hora local y zona IANA del equipo, orden descendente
por fecha y sufijo corto de ID cuando las etiquetas coinciden. Las sesiones sin
fecha fiable conservan su ID como alternativa. El detalle de actividad permite
consultar y seleccionar el ID técnico; los filtros y reportes siguen enviando
ese ID. Si una selección desaparece de la ventana de registros, se conserva
como alternativa explícita en lugar de cambiar el filtro silenciosamente.

Pruebas de servicio: inicio real frente a primer registro, más de 500 eventos y
sesión cerrada. Pruebas de navegador: zona Europe/Madrid, sesiones del mismo
segundo con prefijos coincidentes, fechas ausentes, orden, selección estable,
coherencia de ambos selectores, ID del detalle y ancho de 390 px. Inspección
visual de la vista de actividad a 960×640.

### Validación de esta tanda

- Ruff, formato, catálogo regenerado (1625 puntos), higiene y diff: comprobados.
- Se mantienen los fallos previos de referencias CLI/web bajo Python 3.14
  documentados en la tanda anterior. No se modificaron parsers.

Sin cambio de versión, compilación ni publicación. P97–P100 y las propuestas
P92/P94/P95 mantienen su estado; la matriz ampliada de P90 sigue abierta.

## Ayuda dentro del TUI de LANCTL — 27/10/2026

El caso concreto comunicado por el usuario es `help`: la consola TUI común
suspendía `ManagementScreen`, despachaba la ayuda a stdout y pedía Enter fuera
de la pantalla alternativa. Se confirma ese recorrido en `command_console`.

Se incorpora `ManagementScreen.show_text`: contenido de solo lectura en la
pantalla existente, ajuste al ancho y tamaño actuales, navegación por línea,
página, inicio/fin y regreso con Esc o Enter. El teclado inmediato dispone de
adaptadores POSIX y Windows; POSIX restaura los atributos del TTY en `finally`,
incluidos fallos al dibujar. No se añade una dependencia externa.

`command_console` captura únicamente solicitudes explícitas de ayuda/versión
para el visor, manteniendo los códigos de salida y los `SystemExit` de argparse.
Los comandos `commands` y `pwd` usan también el visor cuando existe pantalla.
No se capturan las aplicaciones interactivas, contraseñas ni TUIs hijos. La CLI
sin TUI conserva su salida habitual. `docs/TUI.md` distingue ahora el anfitrión
de LANCTL del TUI de inventario y documenta las teclas del visor.

Validación:

- Pruebas de consola: ayuda general, ayuda de subcomando, ayuda de launcher,
  versión y comandos informativos permanecen en el visor sin suspender pantalla;
  los TUIs hijos conservan el recorrido de suspensión existente.
- Pruebas del visor: desplazamiento, inicio/fin, páginas y ajuste al redimensionar.
- Pseudoterminal Linux real, datos temporales, proceso `lanctl.py --tui`:
  `help` y `help settings` muestran la ayuda sin emitir la salida de pantalla
  alternativa; Fin desplaza, Esc devuelve al prompt TUI y el modo del teclado
  coincide con el original tanto al volver como al terminar el programa.
- Fallo de dibujo con TTY real: se restauran los atributos originales.
- Suite relacionada (visor, launchers interactivos, expansión access/monitor,
  sesiones físicas y arranque): 106 pruebas correctas antes de ampliar el smoke
  para incluir por separado la ayuda general y la de settings. Esa ampliación
  se comprueba adicionalmente en `tests/test_terminal_ui.py`.
- Ruff/formato, catálogo de errores regenerado y comprobado (1625 puntos),
  higiene y diff comprobados. Los checks de referencias CLI/web mantienen la
  diferencia previa de argparse bajo Python 3.14; no se han cambiado parsers.

Límites: no equivale a reorganizar todos los TUIs de las aplicaciones. El caso
concreto de ayuda queda corregido; el adaptador Windows requiere comprobación
manual. Sin cambio de versión ni publicación.

## P102 · Alta manual de LANIP — 27/10/2026

Se añade Buscar/Añadir elemento junto al campo de búsqueda, con búsqueda como
acción predeterminada. El formulario permite nombre, alias, IDF, IPv4, MAC y
descripción; errores no cierran ni vacían el formulario y cancelar no escribe.
La operación `create_device` pasa por el contexto de proyecto del formulario,
admite ausencia de VLF y aplica el guardado configurado. La operación nueva
`add_manual_device` conserva la política previa de `add_device` para sus clientes.
Cada alta manual recibe un ID interno propio, incluso sin MAC ni IP.

Regresiones específicas: MAC opcional, promoción por escaneo conservando identidad
y nombre, IDF/MAC/alias duplicados, datos inválidos sin escritura, direcciones
compartidas con equipo inactivo y rechazo de actividad reciente, coincidencia
ambigua por IP sin sobrescritura de identidades, contexto obsoleto rechazado y
fallback de claves nuevas con catálogo inglés antiguo sin sobrescribirlo.
La comprobación de actividad utiliza lastSeen (diez minutos) y el estado positivo
conocido por la ventana; el alta no realiza un sondeo de red adicional.

Validación en este entorno:

- `.venv/bin/python -m pytest -q`: **1.618 passed, 83 skipped, 21 deselected,
  1.008 subtests passed**, 89,28 s. Las omisiones no certifican sus plataformas.
- Ruff y formato de fuentes/pruebas afectadas correctos. Catálogo regenerado
  y comprobado (1.628 puntos); referencias CLI/web regeneradas y comprobadas;
  higiene y `git diff --check` correctos. La regeneración de referencias refleja
  también el formato argparse del Python 3.14 de este entorno.

No se han reconstruido instalables ni publicado una versión. La prueba nativa
fue offscreen; no certifica la interacción del gestor de ventanas ni Windows.
Los cambios ajenos que ya existían en el checkout se conservan.

## P104/P105/P106 · Opciones del instalador — 27/10/2026

La petición de continuar las tareas del instalador sustituye la indicación
anterior de registrar únicamente estas tres opciones. Implementación en fuentes:

- P104: tarea Clink independiente de PATH; el registro se condiciona a su
  selección, y desmarcar solicita retirada acotada para el usuario original.
  Se conserva la elección al actualizar; la migración de la antigua integración
  implícita mantiene ese valor salvo override explícito de tareas. No cambia
  la política de configure_clink ni se intervienen perfiles de otras cuentas.
- P105: selector inicial English/Español; mensajes estándar de Inno y mensajes
  personalizados centralizados, incluidos estados, errores, temas, componentes,
  tareas y nombres descriptivos de accesos. UsePreviousLanguage/Tasks mantienen
  las selecciones del asistente; idioma de Setup y programa son independientes.
- P106: página de idioma del programa con opciones generadas del bundle oficial
  de la versión; inglés/español incluidos y tercer catálogo sintético probado.
  Validación de esquema/placeholders, nombres, códigos únicos, rutas y SHA-256.
  Sin conexión ni descarga durante Setup. El runtime instala el seleccionado
  mediante el gestor existente, conserva catálogos personalizados y rechaza
  colisiones de archivo con otro idioma. setup-defaults conserva una instalación
  existente salvo --change-language explícito, sin cambiar tema/plugins previos.
  Se comprueba el exit code antes de confirmar configuración y antes de abrir
  el asistente de cuenta remota; las ACL existentes se aplican previamente.

Pruebas de tests/test_installer_languages.py incluyen proceso real de CLI en
un directorio temporal, seguido de otro proceso que inicializa el idioma desde
la configuración y traduce Listar en español. También se comprueban actualización
sin cambios, cambio explícito, preservación de traducción personalizada, idiomas
no disponibles y bundles dañados antes de escritura. El generador incorpora
un tercer idioma desde metadatos sin enumerarlo en la interfaz. Los contratos
de fuente verifican referencias a mensajes, paridad de claves/placeholders,
casilla condicionada, usuario original, parámetros silenciosos y empaquetado.
Las regresiones existentes de servicio LANMON en Standard se adaptan al catálogo
de mensajes y conservan su comprobación de independencia del binario interactivo.

Los builds Windows y Linux validan los recursos de idioma. LANCTL.spec incluye
el bundle tanto en instalado como en portable. La CI añade inno-source-check:
compila el asistente en Windows con siete archivos inertes en una carpeta temporal,
que borra al finalizar y nunca instala ni publica. No se ha ejecutado ese job
ni un compilador Inno desde esta sesión Linux, donde no hay ISCC/Wine. Esto no
certifica el recorrido visual, UAC, actualización o desinstalación de Windows.
P71/P72 conservan su alcance y estado; no se declara completada la reorganización
en cinco páginas ni la desinstalación completa por estas tres opciones.

Referencias de formato comprobadas con la documentación oficial de Inno:
[selector de idioma](https://jrsoftware.org/ishelp/topic_setup_showlanguagedialog.htm),
[mensajes personalizados](https://jrsoftware.org/ishelp/topic_custommessagessection.htm),
[persistencia de tareas](https://jrsoftware.org/ishelp/topic_setup_useprevioustasks.htm)
y [eventos de instalación](https://jrsoftware.org/ishelp/topic_scriptinstall.htm).

Validación final de estas opciones: **49 pruebas y 6 subpruebas correctas** del
bloque de idiomas, preferencias de instalación, monitor, previews, distribución,
Clink, i18n y referencia web. Incluye 13 casos del nuevo archivo de idiomas.
Ruff global correcto; formato de los siete archivos Python afectados correcto.
El check global de formato detecta dos archivos ajenos preexistentes sin formatear
(test_run_completion.py y complete_run.py), que se conservan sin cambios.
Catálogo actualizado a **1.642 puntos**, referencias CLI/web y recursos de
idiomas comprobados, higiene/diff y sintaxis Bash correctos.

La última integral termina con **1 fallo, 1.633 pruebas y 1.008 subpruebas
correctas, 90 omitidas y 21 deseleccionadas** (87,36 s). El fallo es
`test_worker_exits_when_owner_dies_even_without_windows_job`: el worker devuelve
`RuntimeError: can't start new thread`. Otra pasada observó el mismo error en
`test_revocation_interrupts_callback_and_native_threads`; ambos casos pasan
juntos al ejecutarlos por separado. El runtime no se ha modificado ni se ha
identificado definitivamente la causa; la integral no se declara verde.
La pasada anterior también detectó la referencia web desactualizada tras aparecer
nueva documentación P100 durante el trabajo; se regeneró y su prueba posterior
pasa. No se han alterado esos documentos de inventario P100.


## P100 — Base v2 y primera migración de idiomas — 27/10/2026

Contrato actual e informes reproducibles documentados en `LANG.md`. Se implementan contrato v2 estructurado,
compatibilidad v1, validación estricta, fallback Python/frontend, protección de
claves técnicas históricas, catálogos inglés/español reproducibles y bindings
 explícitos con escape de contenido. La reexportación histórica
`settings_menu.CATEGORIES` se mantiene. La migración cubre partes de los seis
launchers, consolas, ayudas, TUI y ajustes, sin rediseño estético.

Catálogos: 745 claves por idioma, conjuntos y placeholders iguales. Auditoría
estática: 1.025 referencias explícitas, 601 claves distintas, ninguna referencia
reconocida ausente. CSV residual: 1.065 candidatos Python/HTML por clasificar;
contiene datos técnicos y no acredita exhaustividad de JavaScript dinámico.
P100 sigue abierta; no se declara completada la internacionalización integral.


## P100 — Continuación de migración y revisión local (27/10/2026)

- Catálogos oficiales inglés/español: 2.470 claves por idioma; sin diferencias de
  claves/parámetros ni consumidores explícitos inexistentes. 344 archivos auditados,
  2.893 referencias explícitas y 397 candidatos residuales con disposición revisada.
- Suite consolidada: 1.673 pruebas y 1.008 subpruebas superadas; 94 omitidas,
  21 deseleccionadas. Chromium final: 15 casos superados, incluidas cuatro variantes
  de sincronización de proyecto y cambio inglés/español sin modificar datos.
- El conjunto opcional antiguo que fija `channel="msedge"` no puede certificarse
  en este entorno sin Edge. Los fallos funcionales encontrados en el barrido
  (`returnwindow`, expectativa fija de idioma) se corrigieron y se verificaron.
- Ruff, generadores, higiene y diff comprobados. Dos archivos de completado
  preexistentes conservan diferencias de formato ajenas a esta modificación.
- Evidencia y límites: auditoría reproducible en `.tool-reports/languages/`, según `LANG.md`. P100 conserva
  pendientes estética, recorridos nativos completos y certificación de instaladores.


## P107 — rollback y escritor concurrente (03/11/2026)

Cambio en fuentes, rama temporal `codex/p107-import-concurrency`. Se conservaron
los cambios previos de README, backlog, reglas y checklist. Sin commit, fusión,
publicación ni modificación de ramas estables o datos personales.

- `import_storage` lee y valida todos los payloads antes de tocar destinos;
  comprueba sus hashes contra el manifiesto sobre los mismos bytes que escribe.
  Captura los estados anteriores únicamente después de adquirir todos los locks.
- Regresión determinista: otro proceso escribe cooperativamente justo antes de
  adquirir los locks; se inyecta un fallo al tercer reemplazo. El rollback
  conserva esa escritura y elimina el segundo destino inicialmente ausente.
  Un proceso posterior puede adquirir todos los locks. Otra prueba verifica
  orden lexicográfico pese al orden inverso del manifiesto.
- Evidencia de reproducción: ambas regresiones (escritor concurrente y JSON
  inválido al final) fallan con `persistence.py` de HEAD anterior: restaura
  `["old"]` sobre `["concurrent"]` y escribe antes de validar el último JSON.
  Se restauró inmediatamente la fuente corregida y se repitieron las pruebas.
- Idiomas: no cambia presentación ni añade mensajes con significado nuevo; se
  reutiliza el diagnóstico de hash existente. IDs y firmas públicas conservados.
  Catálogo regenerado por desplazamiento/adición de puntos de error.
- Verificación dirigida: `.venv/bin/python -m pytest -q tests/test_persistence.py
  tests/test_file_transaction.py tests/test_audit_integrity.py`: 36 passed.
  Ruff global y formato global: correctos (578 archivos). Catálogo (1664 puntos),
  referencias CLI/web, higiene y `git diff --check`: correctos. Se regeneró
  `reference/catalog.js`, incluyendo la documentación local previa pendiente.
- Alcance: Linux, Python del entorno local, directorios temporales. No se ha
  reconstruido ni certificado un instalable; no hay evidencia Windows nueva.
  Un cierre abrupto sigue requiriendo P109. Un fallo del propio rollback sigue
  requiriendo diagnóstico y recuperación durable; P107 no cierra ese riesgo.

### Diseño conjunto para P108/P111/P109 (pendiente de implementar)

Orden de implementación: P108, contrato P111 y después transacción P109.

1. P108: extraer validadores puros desde los lectores de cada almacén y hacer
   que lector, restore, import y diagnóstico compartan el contrato. No basta
   inferir dispositivos por nombre: hay rutas configuradas arbitrarias.
   Validar una única instantánea del backup dentro del bloqueo, antes de escribir;
   separar sintaxis válida de contrato funcional conocido/desconocido. Conservar
   formatos históricos realmente admitidos, sin aceptar versiones futuras.
2. P111: añadir un manifiesto nuevo, conservando lectura de v1. Usar destinos
   lógicos versionados y resolverlos mediante un mapa explícito proporcionado
   por el servicio llamante (database, groups, physical, configuración y registry).
   El destino externo de un workspace se resuelve por configuración/contexto,
   nunca por una ruta absoluta incluida en el ZIP. Rechazar destinos duplicados,
   alias resueltos a un mismo archivo y rutas inseguras. Para archivos genéricos,
   exigir una raíz explícita estable; no calcularla a partir de archivos presentes.
   v1 conserva su semántica relativa histórica, sin adivinar `database/`.
   Actualizar CLI/web cuando el contrato y sus opciones estén implementados.
3. P109: una vez fijado el mapa de destinos, journal versionado con snapshots
   anteriores verificados, escritura atómica y fsync antes del primer reemplazo.
   Decidir abortar o confirmar mediante un punto durable único; conservar journal
   hasta completar recuperación y fsync de directorios. Resolver integración con
   el journal devices/groups y recuperar antes de cualquier lector/escritor,
   incluidos launchers: recuperar solo al volver a importar sería insuficiente.
   No aceptar destinos arbitrarios procedentes de un journal sin validarlos.
   Probar con procesos terminados realmente después de cada escritura y también
   durante recuperación; repetir recuperación para comprobar idempotencia.

P40/P42: persiste el bloqueo externo ya registrado por falta de editor y paquetes
firmados autorizados. No se han creado firmas ni identidades de confianza.

Resultado de suite general del bloque P107: 1690 passed, 94 skipped,
21 deselected, 1008 subtests passed y 1 failed (108,72 s).
`test_worker_exits_when_owner_dies_even_without_windows_job` falla durante
activación con `RuntimeError: can't start new thread`, antes de probar la muerte
del propietario. También falló aislada con las fuentes corregidas; una ejecución
con `persistence.py` anterior pasó. Esta diferencia no basta para atribuir o
excluir causalidad: queda investigación pendiente, sin declarar suite limpia
ni certificar el candidato. No se relajaron límites ni se omitió la prueba.

## P108/P111 — validación de snapshots y destinos estables (03/11/2026)

Implementación retomada por el chat principal tras detener TASK y pausar su
coordinación automática. Se conservan los cambios anteriores y la rama temporal
`codex/p107-import-concurrency`; sin commit, publicación ni modificación de datos
reales. Hora de corte acordada: 21:00 Europe/Madrid del 03/11/2026; no se abre
otro bloque desde las 20:50. P109 queda como siguiente implementación prioritaria.

### Comportamiento y contratos

- `restore_backup` adquiere los locks de origen/destino, lee una única
  instantánea, valida y escribe esos mismos bytes. No reabre el backup tras
  validarlo. Los errores no sustituyen el archivo de destino.
- Validadores puros compartidos con `DeviceDatabase` y `GroupDatabase`;
  reutilización del contrato IDF existente y de configuración. El registro de
  plugins comparte su validador con el lector, conserva el inicializador `{}`
  histórico y rechaza tipos/versiones inválidos. No ejecuta plugins al validar.
- Las rutas se identifican por configuración o mapa explícito, incluidos
  workspaces externos. No se identifica una base por su nombre. Diagnóstico
  añade `validation` y explica que JSON desconocido solo acredita sintaxis.
- Exportación v2 con raíz relativa explícita o destinos lógicos. CLI usa
  destinos lógicos fijados a las rutas locales antes de importar; el ZIP no
  elige rutas absolutas. Se rechazan mapas incompletos, alias de destino,
  rutas inseguras y fuentes que coinciden con el propio ZIP.
- La API previa sin opciones mantiene la exportación v1; la lectura v1 mantiene
  sus rutas relativas históricas, sin reconstruir directorios por inferencia.
  Un consumidor antiguo que solo soporte v1 rechazará v2. Documentado en
  `docs/STORAGE.md`. Sin cambios de parsers ni IDs públicos del Core.
- Importación prevalidada completa antes de escribir, incluidos contratos
  lógicos. Se conserva P107. No se implementa todavía journal multialmacén ni
  recuperación tras terminación abrupta: P109 sigue pendiente. Los contratos
  desconocidos de archivos genéricos no se certifican funcionalmente.

### Pruebas y controles

Entorno local Linux, Python 3.14.4, datos y copias temporales.

`python -m pytest -q tests/test_persistence.py tests/test_cli.py
 tests/test_extensions.py tests/test_plugin_registry_migration.py
 tests/test_config_isolation.py tests/test_physical_idf_database.py
 tests/test_project_save_policy.py`: **209 passed, 5 subtests passed (4,76 s)**.

Cubren rechazo de estructuras/registros/versiones, conservación exacta del
archivo tras error, formatos históricos, cambio del backup antes y después de
validarlo, exclusión de un escritor en otro proceso, distinción sintaxis/contrato,
rutas configuradas arbitrarias, importación validada antes de cualquier escritura,
round trip CLI real del servicio, opcionales ausentes, destinos externos,
compatibilidad v1, mapas incompletos/duplicados y rutas inseguras.

- Ruff global correcto; formato global: **580 archivos** conformes.
- Catálogos inglés/español y fallback regenerados: **2.492 claves** por idioma;
  manifiesto del instalador y auditoría de consumidores actualizados.
- Catálogo de errores regenerado: **1.683 puntos**. Referencia web regenerada;
  referencia CLI sin cambio de parser. Higiene y diff comprobados al cierre.
- Sin cambios de interfaz visual que requieran recorrido de píxeles; instalables
  y Windows no certificados en este bloque.

La primera invocación con `.venv/bin/pytest -q` no pudo recolectar
`test_web_reference.py` (`ModuleNotFoundError: tools`); se volvió a ejecutar
mediante `.venv/bin/python -m pytest -q`, conforme al checklist. La ejecución
integral comenzó antes de completar P111 y no corresponde a una fotografía
final congelada; deberá repetirse sobre fuentes inmóviles. Se interrumpió
expresamente con SIGINT para cerrar dentro del margen,
con **12 failed, 1.214 passed, 61 skipped, 21 deselected, 1 warning,
981 subtests passed (596,53 s)**. Los fallos reportados están en
`tests/test_plugin_process_runtime.py`: activación/cierre por timeout y lectura
de un PID vacío; no se declara suite limpia ni se atribuye causalidad a P108/P111.
Durante la ejecución se observó RAM e intercambio prácticamente agotados
(7.494/7.628 MiB y 4.325/4.325 MiB, respectivamente).

Repetición aislada posterior de
`test_inventory_projection_and_extension_return_are_transportable` y
`test_worker_exits_when_owner_dies_even_without_windows_job`:
**2 passed (0,99 s)**. Esto no resuelve P114 ni certifica ausencia de fugas;
se conserva la investigación pendiente, sin relajar límites ni ocultar fallos.
La ejecución integral terminó tras SIGINT; sus procesos de pytest, forkserver y
resource tracker ya no estaban presentes al comprobar el cierre.


## P109 — recuperación durable de importaciones múltiples (03/11/2026)

Segunda tanda autorizada con límite de las **21:30 Europe/Madrid** del mismo
03/11/2026 y condición de detener nuevas tareas al 20 % de cuota restante. Se
mantiene TASK y su automatización detenidos; implementación directa en el chat
principal, conservando cambios anteriores. La cuota expuesta es semanal Codex,
no una cuota diaria de ChatGPT; la última consulta del bloque mantiene 91 %.

### Implementación y límites

- `core/storage_import.py`: journal versionado con snapshots anteriores,
  checksums, marcadores por destino y fases `prepared`, `committed` y
  `rolled-back`. Escrituras atómicas, fsync y sincronización de directorios
  creados antes de sustituir datos; backups sincronizados y conservados.
- Antes de `committed` se revierte el conjunto; después se conserva el conjunto
  nuevo y se termina la limpieza. Una interrupción en la propia recuperación
  permite repetirla, incluidos destinos inicialmente ausentes. Un rollback
  fallido conserva journal/marcadores y la causa; diagnóstico con origen
  `LANCTL.Storage.Import.Recovery`, código `STORAGE.IMPORT.RECOVERY_FAILED`.
- Rutas canónicas, snapshots y correspondencia journal/marcador/destino se
  verifican antes de restaurar. No se siguen journals o marcadores simbólicos.
  Un destino sin marcador en fase preparada solo se admite sin escribirlo si
  conserva exactamente su estado anterior; no se sobrescribe un cambio ajeno.
  Los snapshots se mantienen en metadatos locales, no se imprimen en logs.
- Bloqueos compartidos: recuperación antes de adquirirlos y nueva comprobación
  tras esperar, liberando todos antes de recuperar el conjunto. Mantiene orden
  determinista y reentrada; no se adquieren otros destinos mientras se conserva
  un conjunto obsoleto durante el reintento de recuperación.
- Lectores de dispositivos, grupos, configuración, plugins y físico recuperan
  antes de abrir datos. La transacción previa devices/groups se resuelve antes
  del snapshot cuando se proporciona el contexto de esas rutas. El fingerprint
  de proyecto propaga `ImportRecoveryError` y no recurre a lectura directa.
- Un cierre antes de terminar la publicación de marcadores no ha cambiado datos;
  el journal huérfano de esa raíz se recoge al siguiente import o recuperación
  explícita. Los cierres posteriores se recuperan al abrir destinos vinculados,
  sin volver a ejecutar importación. Archivos `.lock` persistentes son normales.
- No se certifican cortes eléctricos reales, Windows ni nuevos instaladores.
  En Windows sigue aplicando el límite existente del adaptador de directorios.
  Escritores externos que no usen las rutas y locks compartidos quedan fuera
  del contrato. Documentación operativa: `docs/STORAGE.md`.

### Verificación sobre fuentes finales inmóviles

Linux, Python 3.14.4, procesos nuevos y datos temporales. Pruebas nuevas en
`tests/test_storage_import_recovery.py`: terminaciones reales al publicar el
journal, cada marcador, cada archivo, confirmación y limpieza; rutas internas y
externas; otro cierre durante cada paso de recuperación y su limpieza; archivos
originalmente ausentes; fallo del propio rollback y posterior reintento; marcador
incompatible/checksum corrupto; lectores reales de los cinco almacenes; un
escritor posterior; espera de lock durante importación que confirma o muere;
convivencia con journal devices/groups y bloqueo del fallback del fingerprint.
Se mantienen las regresiones deterministas P107, adaptando la interceptación
al nuevo límite compartido de adquisición y al lock adicional del journal.

`python -m pytest -q tests/test_storage_import_recovery.py
 tests/test_persistence.py tests/test_file_transaction.py tests/test_cli.py
 tests/test_config_isolation.py tests/test_plugin_registry_migration.py
 tests/test_backlog_startup.py tests/test_help.py
 tests/test_physical_project_persistence.py tests/test_physical_save_modes.py
 tests/test_physical_idf_database.py tests/test_project_save_policy.py`:
**306 passed, 595 subtests passed (17,75 s)**.

Posteriormente se ejecuta `python -m pytest -q --maxfail=1` sobre las mismas
fuentes, sin ediciones de código durante la ejecución. Recorre la suite completa
sin alcanzar ningún fallo: **1.761 passed, 94 skipped, 21 deselected,
1 warning, 1.008 subtests passed (117,04 s)**. Las deselecciones corresponden a
la configuración existente; no se han añadido exclusiones ni relajado límites.
El aviso es `PytestUnhandledThreadExceptionWarning` en
`test_runtime_failure_never_reports_cleanup_success_or_allows_new_generation`:
el watcher encuentra la excepción inyectada `OSError: termination unavailable`.
Esta ejecución correcta no resuelve la intermitencia previa P114 ni elimina
el aviso; ambos quedan pendientes de investigación.

Ruff global correcto y **582 archivos** con formato conforme. Catálogos
regenerados con **2.493 claves** inglés/español y manifiesto del instalador;
auditoría, catálogo de **1.710 puntos de error** y referencia web regenerados.
Controles de generados, CLI/web, higiene y diff se comprueban al cerrar el bloque.
No cambian parsers, permisos, firmas públicas ni IDs `a.b.c.d`; el journal es un
contrato interno versionado nuevo. Sin commit, push ni publicación.

P107/P108/P109/P111 quedan corregidas en fuentes y verificadas en Linux; la
certificación de distribución/Windows permanece en P32/P115. Se ha revisado
P110 y documentado su separación necesaria entre medición y efectos. El avance
posterior de admisión del pool figura a continuación y no anuncia terminación
de handlers que sigan vivos.


## P110 — avance parcial: admisión y capacidad del pool (03/11/2026)

Corregidos dos problemas concretos de `MonitorWorkerPool` sin cambiar el contrato
de los handlers: `executor.submit` rechazado dejaba adquirida una plaza del
semáforo sin Future ni callback que la devolviera; `close` podía cerrar el
executor mientras otro hilo ya había superado la comprobación de admisión.

La comprobación/captura de capacidad y entrega al ejecutor se serializan con
el cambio de estado cerrado. Si no se acepta el envío, se libera la capacidad
y se propaga la excepción original. Registro de callbacks y espera de drenado
fuera del lock de admisión para no bloquear un callback que cierre el pool.
No se cambia el comportamiento de timeout, cancelación o persistencia del
servicio: **P110 continúa pendiente**, especialmente para handlers no
cooperativos y escrituras tardías sobre sesiones cerradas o sustituidas.

`python -m pytest -q tests/test_monitor_pool_admission.py tests/test_monitor.py
 tests/test_monitor_integration.py tests/test_monitor_data.py`:
**33 passed (0,90 s)**. Las tres regresiones nuevas comprueban reutilización de
la plaza tras rechazo, orden de admisión/cierre con eventos y cierre desde un
callback sin retener el lock. Todos los hilos de prueba se liberan y esperan;
no se deja ningún handler artificial ejecutándose al cerrar.

Una invocación inicial incluyó por error el nombre inexistente
`tests/test_monitor_operations.py` y no recolectó pruebas; se corrigió la lista
antes de ejecutar la comprobación anterior. No se ocultaron fallos ni se
alteraron exclusiones del proyecto.

Ruff global correcto y **583 archivos** con formato conforme. Catálogo de errores
regenerado: **1.711 puntos**, auditoría de idiomas y referencia web regeneradas.
Sin nuevos textos de presentación, parsers ni contratos públicos; sin commit,
push o publicación. La suite general final sobre estas fuentes se registra
abajo al terminar, antes del corte de las 21:30 Europe/Madrid.

Resultado general final tras el avance del pool:
`python -m pytest -q --maxfail=1` termina la suite completa con **1.764 passed,
94 skipped, 21 deselected y 1.008 subtests passed (142,19 s)**. No hay fallos
ni avisos en esta ejecución; esto no explica ni cierra los fallos/avisos de
plugins observados en ejecuciones anteriores (P114). Código sin ediciones
durante la comprobación. Identidad de los dos componentes nuevos/modificados
centrales de esta tanda (SHA-256):

- `core/storage_import.py`: `6aca1badba21cb263c1414945f22193c42a47b3e0991d35a24a9f342a8cb1153`.
- `apps/monitor/scheduler.py`: `8245227c28f7ebaba25fa7c13a0539e6441aa55b6da7142c904ae934adb2bb8c`.

Controles finales correctos: Ruff/formato global, catálogo de errores,
referencias CLI/web, catálogos y manifiesto de idiomas, auditoría de consumidores,
higiene y diff normal/preparado. Sin nuevos instalables ni certificación Windows.
El código queda guardado en la rama temporal; no se prepara ni publica un commit.
La siguiente tarea sigue siendo completar P110 (plazos, cancelación y efectos
asociados a la generación de sesión); la corrección de admisión no la cierra.


## P110 — segundo avance parcial: callbacks obsoletos (03/11/2026)

Tanda autorizada hasta las **21:45 Europe/Madrid**. Al iniciar eran las 21:38 y
la cuota disponible expuesta seguía al 91 %. No se reanuda TASK ni su automatización.

El scheduler comprueba bajo su lock si la tarea fue cancelada, se canceló el
scheduler o se sustituyó el objeto asociado al mismo ID. Un callback recibido
cuando ya es obsoleto libera `inflight` y termina antes de notificar errores,
modificar los contadores de fallo o reprogramar esa tarea. La entrega del callback
externo queda fuera del lock añadido para esa comprobación; no se introduce una
espera de cancelación sobre un callback externo no cooperativo.

**Límite explícito:** la comprobación protege callbacks que ya son obsoletos al
llegar. No revoca un callback que ya superó esa frontera, ni cancela el handler
activo o sus escrituras internas. Por ello P110 conserva el trabajo de
presupuesto temporal, generación de sesión, separación de medición/persistencia
y cierre confirmado. No se presenta este avance como solución completa de P110.

`python -m pytest -q tests/test_monitor_cancelled_callbacks.py
 tests/test_monitor_pool_admission.py tests/test_monitor.py
 tests/test_monitor_integration.py tests/test_monitor_data.py`:
**37 passed (0,92 s)**. Regresiones nuevas para cancelación individual, global,
sustitución del mismo ID y cancelación desde otro hilo solicitada por el manejador
de errores. Se comprueba ausencia de notificación obsoleta, liberación de
`inflight`, ausencia de reprogramación y finalización de los hilos de prueba.

Sin nuevos textos de presentación ni cambios de parser, contrato de handlers,
permisos o IDs públicos. Catálogo, auditoría y referencia web regenerados.
La suite general final se ejecuta sobre código inmóvil y se registra al terminar;
si alcanza el margen de cierre, se interrumpirá sin declararla validada.

Cierre de la tanda 21:45: Ruff global y formato (**584 archivos**) correctos;
catálogo de **1.711 puntos**, referencias CLI/web, idiomas/manifiesto, auditoría,
higiene y diffs correctos. La suite general `python -m pytest -q --maxfail=1`
se interrumpió expresamente con SIGINT antes del límite horario, sin completarse.
Durante su teardown pytest produjo `KeyError` en el stash de la fixture
`tmp_path`, después del `KeyboardInterrupt` en `glob`; no entregó un resumen
numérico final utilizable. Esta ejecución no certifica la suite general de este
último cambio ni se interpreta como un fallo funcional demostrado del monitor.
Las **37 pruebas relacionadas** anteriores sí terminaron correctamente.
P110 sigue abierta. No se generaron instaladores ni se publicaron cambios.

## P110 — recuperación tras presión de memoria (04/11/2026)

El kernel registra un OOM global el 03/11 a las 22:33:54 y la terminación de
un proceso ChatGPT. No demuestra qué componente originó toda la presión de
memoria. La ejecución general anterior perdió su sesión y no tiene un resultado
final recuperable: no se declara validada. Al retomar había aproximadamente
1,4 GiB disponibles y 4,0 de 4,2 GiB de swap ocupados. Se sustituyen las suites
completas y navegadores por grupos secuenciales pequeños, con salida a archivo.

Se corrige la salida de `MonitorService.foreground`: al confirmar la parada
sale del bucle sin esperar una señal adicional. No sale mientras siga pendiente
el drenado. Regresión y grupo de presupuesto/cancelación/admisión:
**30 passed (0,70 s)**; registro `/tmp/lanctl-monitor-recovery-tests.log`.
Ruff y formato de ambos archivos correctos, catálogo regenerado con **1.731
puntos**, diff sin errores. P110 permanece abierta: faltan revisar el arranque
concurrente/parada y completar la verificación de los cambios de esta tanda.
No se certifican instaladores ni Windows. No se modifican procesos del usuario.

### P110 — hijo de arranque retrasado (04/11/2026, 00:35 Madrid)

Arranque y reinicio pasan por entorno privado el ID de la sesión prevista al
proceso hijo. Si llega después de cancelar esa sesión o de crear otra, termina
sin crear ni adoptar sesiones; si encuentra su sesión ya en `stopping`, confirma
su cancelación sin arrancar sondas. La llamada directa a foreground sin ese
entorno conserva su comportamiento anterior. El entorno heredado se limpia antes
de construir uno nuevo. No se añade una opción pública ni texto visible.

Regresiones para sesión ausente, sustituta y parada solicitada, junto a monitor
e integración: **51 passed (0,95 s)**, salida guardada en
`/tmp/lanctl-monitor-startup-tests.log`. Ruff/formato y diff correctos; catálogo
regenerado, 1.731 puntos. Grupo secuencial pequeño, sin navegador ni suite general.
**Parcial:** aún debe protegerse la ventana entre leer la sesión y publicarla
activa en `MonitorService.start`; esta corrección no cierra P110.

### P110 — publicación de sesión frente a parada concurrente (04/11, 00:45)

`SessionManager.activate` comprueba la sesión vigente y publica su estado bajo
la misma transacción que ordena las solicitudes de parada (BEGIN IMMEDIATE en
SQLite, lock en memoria). El foreground exige que siga existiendo su sesión;
si fue parada o sustituida entre la lectura inicial y el inicio del servicio,
termina cancelado antes de crear el pool. Se elimina la posterior escritura
incondicional de `active`, que podía sobrescribir `stopping`. Una parada posterior
a esta publicación conserva su estado y revoca las mediciones mediante las
comprobaciones de generación/sesión ya implementadas.

Tres regresiones con dos conexiones SQLite y una copia de sesión obsoleta:
parada solicitada, cancelación confirmada y sesión sustituta. Comprueban estados
sin cambios, ausencia de pool y de evento de inicio. Grupo secuencial monitor,
ejecución e integración: **54 passed (0,84 s)**; registro
`/tmp/lanctl-monitor-activation-tests.log`. Ruff/formato de cuatro archivos y
diff correctos; catálogo generado y comprobado, **1.732 puntos**. Se reutiliza
la traducción de cancelación; sin parser ni IDs públicos nuevos. La API `start`
conserva argumentos previos y añade únicamente un keyword opcional.

P110 sigue abierta hasta documentar el protocolo global y completar comprobaciones
por grupos. No se ha repetido la suite completa: la swap continúa llena.

### P110 — protocolo cooperativo del dueño (04/11, 00:55 Madrid)

Los procesos foreground nuevos anuncian `session-request-v1` en el lock cuya
identidad ya se verifica. Stop/restart solicitan la parada en SQLite y no envían
SIGTERM al dueño nuevo: en Windows esa señal podría terminarlo sin drenado. Los
dueños anteriores conservan el mecanismo heredado. Reinicio mantiene su espera
por salida real antes de crear sustituto. Se documentan presupuesto, persistencia,
propiedad del trabajo pendiente y límites de handlers arbitrarios en MONITOR.md.

Regresión del recorrido stop → estado stopping → ciclo del dueño → cancelación
confirmada, prohibiendo señales; lock real con/sin protocolo anunciado. Grupo
secuencial: **56 passed (0,84 s)**, registro
`/tmp/lanctl-monitor-protocol-tests.log`. Ruff correcto; 25 archivos con formato
conforme; catálogo regenerado, 1.732 puntos; diff correcto. Sin navegador ni suite
completa. Pendiente completar los grupos de controles y verificar reinicio con
el nuevo protocolo; P110 sigue abierta y no se certifica ejecución nativa Windows.

### P110 — reinicio y controles por grupos (04/11, 01:05 Madrid)

Regresiones de reinicio cooperativo: espera al drenado real antes de crear y
pasar el ID del sustituto; si el dueño no confirma salida en cinco segundos,
conserva stopping y no crea otro. Sin señales ni procesos reales en estas pruebas.
Grupo monitor completo relacionado: **70 passed (1,03 s)**, registro
`/tmp/lanctl-monitor-final-group.log`. Grupo scanner/idiomas/Clink/instalador:
**64 passed, 6 subtests passed (4,52 s)**, registro
`/tmp/lanctl-monitor-adapters-group.log`. Ambos secuenciales y sin navegador.

Ruff correcto y formato corregido en una línea de la prueba; 25 archivos
conformes. Idiomas (2.500 claves), manifiesto instalador, referencias CLI/web,
catálogo (1.732 puntos), higiene y diff correctos. La auditoría P100 detectó su
informe obsoleto y se regenera, sin cambiar clasificaciones manuales.

**No cierre:** al revisar los efectos restantes se detecta que mantenimiento
comprueba vigencia antes de aggregate/cleanup, pero no mantiene la exclusión de
publicación durante la escritura; descubrimiento resuelve su incidencia con
state lock, sin la transacción frente a otro proceso. Deben usar el guard de
efectos y tener regresiones antes de cerrar P110. No se confunden los controles
correctos con haber resuelto estas ventanas. Sigue pendiente la suite general
por la presión de memoria ya documentada.

### P110 — mantenimiento y descubrimiento (04/11, 01:15 Madrid)

MetricsStore declara mantenimiento cooperativo: aggregate/cleanup aceptan budget
opcional (llamadas previas compatibles) y entran en execution_effects antes de
sus transacciones de escritura. Las lecturas de cálculo quedan fuera de state
lock; los checkpoints entre resoluciones/filas evitan nuevas escrituras fuera de
presupuesto. El servicio pasa presupuesto solo a adaptadores que anuncian esa
capacidad, conservando adaptadores heredados y sus límites documentados.
Descubrimiento resuelve su incidencia bajo el guard transaccional y emite historia
fuera de SQLite. La resolución final de mantenimiento usa el mismo guard.

Dos regresiones con dos conexiones SQLite solicitan parada justo antes de la
frontera de escritura: no se crean agregados ni se borran muestras. Grupo
monitor execution/data/integration: **47 passed (0,61 s)**, registro
`/tmp/lanctl-monitor-effects-tests.log`. Ruff correcto; ajustado formato de una
línea. Catálogo regenerado (1.732 puntos), diff correcto. Sin suite completa ni
navegador. Se mantienen controles finales pendientes y P110 abierta.

### P110 — cierre funcional en fuentes (04/11, 01:25 Madrid)

Regresión adicional de descubrimiento con dos conexiones: una parada externa
justo antes de la resolución no cierra la incidencia ni genera evento de éxito.
La publicación de stopping y de su diagnóstico pendiente también comprueba el
propietario y escribe bajo la misma transacción, evitando recrear un estado
activo entre lectura y escritura desde otro proceso.


Ruff y formato (25 archivos), catálogo generado/comprobado (1.732 puntos), higiene,
diff, idiomas (2.500 claves), manifiesto, referencias CLI/web y auditoría de
consumidores regenerada/comprobada correctos. Sin textos nuevos en esta última
fase. Contrato de presupuesto, dueño, parada cooperativa y límites documentado
en MONITOR.md. P110 se marca corregida en fuentes por sus criterios específicos.
No se declara suite general superada tras OOM, certificación Windows ni nuevo
instalable: esas verificaciones siguen en P115/P32. Un handler arbitrario que
ignore cancelación conserva propietario/stopping, sin anunciar cierre falso;
plugins con escrituras fuera de adaptadores cooperativos requieren aislamiento.
No se ha publicado, fusionado ni enviado ningún cambio. Siguiente prioridad P112.

## P112 — captura incremental, primer avance (04/11, 01:35 Madrid)

El runner remoto por defecto drena stdout/stderr con pipes no bloqueantes y
retiene como máximo 1 MiB agregado, descartando exceso hasta salida/timeout.
Conserva runners inyectados. Sin temporales ni hilos lectores. POSIX usa grupo
propio; Windows requiere certificar pipes no bloqueantes de Python 3.12+.
Pruebas reales: 16 MiB en ambos streams reteniendo 64 KiB, salida pequeña y
retorno, timeout y cancelación con hijo recogido/pipes cerrados. Con test_access:
31 passed (6,05 s), registro /tmp/lanctl-p112-initial-tests.log. Ruff corregido,
formato, catálogo e higiene comprobados. P112 abierta: medir concurrencia y
memoria, Unicode/tamaño final, descendientes y controles nativos pendientes.
No se ejecutó suite completa ni navegador; permisos/autenticación conservados.

### P112 — tamaño final, idiomas y cancelación (04/11, 01:45 Madrid)

La respuesta final incluye el marcador dentro de MAX_OUTPUT, también cuando
la sustitución de UTF-8 inválido amplía el texto decodificado. El adaptador pasa
el límite al runner y admite cancel_event opcional, devuelve 130 al cancelar;
timeout conserva 124 e ID de diagnóstico. Cuatro recursos bilingües nuevos;
catálogos/manifiesto generados (2.504 claves). Regresiones de Unicode multibyte
y bytes inválidos con límite de 128 bytes, inglés y español instalados en tmp.

La prueba de timeout anterior asumía un literal español aunque el catálogo por
defecto fuese inglés: falló tras traducirlo. Se reemplaza esa suposición por
comprobar estado recuperable e identidad de error; los nuevos casos verifican
los idiomas con catálogos aislados. No se cambia la selección del usuario.
P112 permanece abierta para medición concurrente y comprobación de descendientes.
Resultado del grupo tras el ajuste: **35 passed (6,27 s)**, registro
`/tmp/lanctl-p112-output-tests.log`. Ruff correcto; idiomas/manifiesto,
catálogo de 1.736 puntos, higiene y diff correctos. Auditoría regenerada/comprobada.

### P112 — medición concurrente y descendientes Linux (04/11, 01:55 Madrid)

Dos comandos simultáneos emiten **128 MiB** entre stdout/stderr, con buffers
pequeños en los hijos; cada resultado retiene exactamente **1 MiB**. Prueba con
tracemalloc: pico Python **3.282.141 bytes**, por debajo del límite de regresión
16 MiB. Medición aislada adicional: **3.284.044 bytes** de pico Python; máximo RSS
del padre **26.380 → 31.184 KiB**, máximo RSS de un hijo **26.696 KiB** según
getrusage. Estos máximos describen esta carga, no son una garantía del RSS total
para cualquier comando ni una suma instantánea de todos los procesos.
JSON: `/tmp/lanctl-p112-memory-measurement.json`.

Prueba Linux con padre terminado e hijo manteniendo pipes: alcanza el timeout,
limpia el grupo y no deja un descendiente ejecutándose (se admite zombie hasta
que init lo recoja). Grupo de captura: **10 passed (1,05 s)** en
`/tmp/lanctl-p112-memory-tests.log`. Documentado contrato y límites en ACCESS.md.
P112 conserva pendiente la revisión final y certificación Windows; no se vuelve
a lanzar una suite general con la swap ocupada.

### P112 — cierre en fuentes (04/11, 02:05 Madrid)

La cancelación del runner se verifica ahora durante la ejecución, mediante evento
activado después de crear el hijo; se comprueban hijo recogido, pipes cerrados
y temporizador de prueba finalizado. Grupo final access/edges/salida CLI/settings
remotos/captura: **93 passed (17,76 s)** en
`/tmp/lanctl-p112-final-access.log`. Sin navegador, suite completa ni paralelismo
entre grupos; solo la medición específica usa dos capturas simultáneas pequeñas.

Ruff, formato (4 archivos), idiomas (2.504 claves), manifiesto/fallback, referencias
CLI/web, auditoría de consumidores, catálogo (1.736 puntos), higiene y diff
correctos. Sin nuevos parsers ni permisos. Se conserva el runner inyectado y se
explica que su memoria depende de su implementación. P112 corregida en fuentes;
las garantías locales medibles se detallan arriba. Windows necesita certificación
nativa P115/P32 y no se afirma limpieza de todos sus descendientes. La presión
de memoria global anterior no se atribuye a esta ruta sin evidencia.

Fuentes primarias consultadas para la revisión de pipes Windows:
- https://docs.python.org/3.13/library/os.html#os.set_blocking
- https://github.com/python/cpython/issues/101881
- https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-readfile

Estas referencias describen soporte de la plataforma, no sustituyen una prueba
nativa de LANCTL. No se cambian rutas de fallback para capturar sin límite.
Siguiente bloque: contexto/autorización P90/P88/P103 y entorno provisional P98/P99.

## P90/P88/P103/P98/P99 — auditoría conjunta sin proyecto (04/11, 02:15)

Nuevo test_no_project_actions.py: bootstrap, project_state por project_call y
preferencias en seis launchers sin VLF; LANIP hace alta/edición/eliminación manual,
MAC opcional y guarda de contexto obsoleto conservando datos. No exige proyecto
para esas acciones ni cambia configuración personal. Pruebas con almacenes tmp.
Junto a project_sync y desktop_close_project: **37 passed, 1 skipped (2,88 s)**
en `/tmp/lanctl-no-project-matrix.log`. Ruff y formato correctos; diff limpio.


## P98/P99 — base explícita de entorno provisional (04/11, 02:25 Madrid)

Nuevo core/projects/provisional.py prepara un workspace UUID vacío e independiente
con red/grupos/físico, monitor y rutas privadas propias; devuelve configuración
de operación sin guardarla globalmente ni copiar inventario histórico. Metadata
versionada con fingerprint inicial compatible con detección existente de cambios.
Reapertura explícita comparte datos; documentos incompletos/versiones desconocidas
fallan sin reiniciar archivos. Se rechazan enlaces que salgan del directorio.


### P98/P99 — guardado verificable del provisional (04/11, 02:35 Madrid)

save_provisional_project guarda bajo locks una instantánea VLF sin dispositivos
reservados añadidos implícitamente. Verifica el archivo y lo materializa aparte,
comparando fingerprint de red/grupos/físico con el origen. Nunca cambia selección
ni marca limpio el provisional: permanece disponible ante cancelación/reintento.
Sobrescritura de destino prohibida. Credenciales y auditorías privadas se excluyen
explícitamente mediante rutas temporales vacías; no altera sus archivos originales.


### P98/P99 — propietarios y reserva de cierre (04/11, 02:45 Madrid)

El servicio provisional registra propietarios por ID de sesión viva del
coordinador, vinculado al principal real del SO. Una reserva con token exclusivo
serializa cierres y conserva al propietario hasta confirmar cierre nativo. Otras
incorporaciones y escrituras que usan provisional_operation quedan bloqueadas;
cancelar con el token correcto restaura el trabajo, sin borrar datos. Se depuran
referencias a sesiones muertas; la consulta se hace bajo lock de metadata.


### P98/P99 — decisión y confirmación del cierre (04/11, 02:55 Madrid)

Servicio de cierre en dos fases: preparar decisión sin liberar dueño y confirmar
tras cierre nativo correcto. Intermedios conservan cambios compartidos; último
con cambios exige guardar o descartar. Guardado se ejecuta fuera del lock simple
de metadata, evitando invertir el orden del conjunto de locks de almacenamiento;
la reserva bloquea escrituras cooperativas mientras tanto. Guarda fingerprint
del VLF verificado y lo compara antes de confirmar. Fallo deja propietario/datos
y permite cancelar. Descarte marca el entorno cerrado, sin borrar archivos ajenos
ni destruir el origen recuperable. Incorporarse a un entorno cerrado se rechaza.


### P98/P99 — validación del protocolo antes de activarlo (04/11, 03:05)

Se rechazan schemaVersion desconocida, principal ajeno y tipos inválidos del
registro de propietarios antes de escribir metadata. Tres regresiones conservan
el documento inválido byte a byte. No se migra ni se reinicia corrupción.


## P71.4 — respuesta de cuenta preliminar y canales de proceso (04/11, 03:15)


### P71 — recorrido normal/avanzado del instalador Linux (04/11, 03:25)

La bienvenida permite elegir explícitamente modo avanzado. En modo normal no se
ofrece crear cuenta remota ni se visita su página; aunque quedara marcada una
selección anterior, el plan efectivo y su resumen no crean cuenta. Al volver a
normal se limpian los campos de contraseña; opciones no sensibles se conservan.
Modo avanzado mantiene el formulario opcional y sus validaciones existentes.

Los mensajes bilingües del asistente se trasladan sin cambiar claves a
packaging/linux/setup_messages.py, independiente del código operativo y del idioma
del programa. Import estático conserva empaquetado por PyInstaller; no se compila
un instalable aquí. Las pruebas de solicitudes de cuenta ahora seleccionan
explícitamente avanzado, acorde al nuevo contrato.


## P72 — inventario de recursos y planificación sin borrado (04/11, 03:35)

Nuevo installation_inventory registra archivos concretos creados por instalador,
con esquema, raíz, ruta relativa y hash. write_shortcuts Linux registra accesos
por aplicación, escritorio elegido por xdg-user-dir y completado Bash, bajo
~/.local/state/lanctl/installation-files.json. No explora perfiles ajenos ni datos
personales existentes para inferir propiedad por nombre.

El planificador recibe raíces permitidas de un resolvedor externo al manifiesto;
rechaza paths relativos, escapes, symlinks/junctions y esquemas desconocidos.
Clasifica archivos intactos, modificados, ausentes e inseguros. **No borra nada**:
la ejecución posterior deberá revalidar bajo las garantías de la plataforma y
no tratar un manifiesto editable por un usuario como autorización elevada.

Regresiones: archivos propios intactos frente a modificados/ajenos, manipulación
../, redirección simbólica y esquema inválido conservado. Junto al instalador:
**16 passed (0,70 s)** en `/tmp/lanctl-installation-inventory.log`. Ruff/formato,
idiomas (2.509 claves), catálogo (1.755 puntos) generados. P72 sigue abierta:
faltan Windows, datos/proyectos, servicios y el recorrido de eliminación completa.
No se ejecuta desinstalador ni se elimina contenido del usuario.

### P71/P72 — conservar integración personalizada al actualizar (04/11, 03:45)

El instalador Linux escribe accesos/completado con el servicio de inventario:
si un archivo existente no coincide con el contenido generado ni con su huella
registrada anterior, conserva el archivo y devuelve un conflicto recuperable.
Las actualizaciones propias intactas sí se aplican y actualizan el inventario.
Hashes calculados en streaming, sin leer archivos ajenos enteros en memoria.
Bloqueo conjunto de archivo y manifiesto; no se concede al manifiesto editable
capacidad de desinstalar como administrador.


## P114 — limpieza al rechazar hilos de arranque (04/11, 03:55 Madrid)

Sin agotar RAM se inyecta RuntimeError en Thread.start. Se reproducen huecos del
host: crear el lector IPC podía fallar antes de registrar el proceso para cleanup;
fallar el watchdog dejaba un objeto Thread sin iniciar cuyo join ocultaba el fallo
original. Ahora se registra propiedad antes de crear el lector, se incluye su
arranque en el guard de limpieza y se admite ausencia de lector/watchdog iniciado.
El worker incluye inicio del watcher en su frontera de errores IPC, conservando
causa y cerrando su conexión si no puede iniciar el hilo.

Tres regresiones: fallo de lector y watchdog con procesos reales recogidos,
conexiones/referencias retiradas y RuntimeError original conservado; fallo de
watcher hijo reportado antes de activar plugin. **3 passed (0,13 s)** en
`/tmp/lanctl-plugin-start-cleanup.log`. No se cambian límites de memoria/tiempo,
permisos ni política de aislamiento. No prueba la causa del rechazo intermitente
original; P114 continúa abierta. Se evita ejecutar un conjunto grande de plugins
bajo la presión de memoria global actual.

## P97 — petición de reporte a LANMON ya abierto (04/11, 04:05 Madrid)


El receptor restaura/muestra ventana y notifica al frontend con JSON serializado.
El frontend abre la vista y conserva borrador/origen ya existentes con aviso,
sin abrir GitHub ni publicar nada. Tres mensajes bilingües; 2.513 claves.
Regresiones de entrega/ack a sesión real, rechazo de origen ajeno/destino erróneo
y forward del segundo arranque. Con coordinación/startup/soporte: **41 passed,
6 skipped (3,82 s)**, `/tmp/lanctl-monitor-view-delivery.log`. Ruff/formato y
sintaxis Node correctos; catálogo 1.760 puntos, higiene y diff correctos.

**Parcial:** no se prueba foco real/minimización ni borrador visual con navegador
por memoria. Falta verificar origen perteneciente a otro proyecto y solicitud
cuando desaparece la sesión de origen. Un ack significa recepción del comando,
no certifica permiso del gestor de ventanas para robar foco. P97 abierta.

### P97 — origen de reporte entre proyectos y límite de actividad (04/11, 04:15)

monitor_activity aplica el filtro de sesión en SQL antes del límite de 500, sin
excluir esa sesión por el proyecto mostrado actualmente en LANMON. Mantiene el
catálogo de otras sesiones visible. prepare_report incorpora el proyecto obtenido
de los registros del origen, sin aceptar un proyecto arbitrario del formulario.


## P113 — validadores fuera de las interfaces (04/11, 04:25 Madrid)

Se extrae layout puro a shared/tui_layout.py y preferencias de teclas/footer a
shared/tui_keyboard.py. settings_policy/catalog importan esas capas compartidas.
Los módulos históricos LANIP TUI reexportan los mismos objetos; decodificación
Windows/POSIX, terminal y etiquetas propias permanecen en su adaptador. Se
conservan firmas, formatos, constantes y comportamiento de validación.


Ruff y formato (7 archivos), catálogo generado (1.760 puntos), auditoría de idiomas
regenerada/comprobada, referencias CLI/web, higiene y diff correctos. No nuevos
textos ni cambios de traducción: literales preexistentes conservados, P100 mantiene
su alcance. No se repite suite general ni navegador por memoria.


## P115 — validación amplia con memoria acotada por proceso (04/11, 04:35)


Controles globales previos: Ruff correcto, **601 archivos** con formato conforme,
idiomas (2.513 claves), manifiesto, auditoría, catálogo (1.760 puntos), referencias
CLI/web, higiene, diff y pip check correctos. Sintaxis Node de todos los JS
correcta. Durante cada bloque no se modifica código de aplicación ni pruebas.

### P115 — resultado de validación dividida (04/11, 04:45 Madrid)


Primero se completaron 43 archivos; el test frío de iconos se corrigió como se
detalla arriba y se reanudaron los restantes. No se modificó producción entre
ambos bloques. El último bloque tardó **115,99 s**, con fuentes de aplicación,
pruebas, JS y asistente Linux inmóviles durante su ejecución. SHA-256 del conjunto
final: `ac6bf12fca20525cf437d4a061e61a2fed84b9eeee4a9dbbbd5e34d158becc2d`.
Resultados detallados: `/tmp/lanctl-group-validation/state.json` y
`/tmp/lanctl-group-validation/aggregate.json`; logs separados en ese directorio.


### P97 — reutilización directa y fallo visible (04/11, 04:55 Madrid)


### P71/P72 — memoria y corrupción del inventario (04/11, 05:15 Madrid)

Lectura incremental limitada a 1 MiB y máximo de 4.096 recursos; JSON profundo,
UTF-8 inválido, huellas mal formadas y registros duplicados fallan sin reiniciar
el manifiesto. La escritura valida capacidad antes de crear/reemplazar el recurso
y registra la huella del contenido generado, sin adoptar una edición concurrente.
La deselección de completado usa el inventario, sin leer enteros archivos ajenos.

Cinco regresiones nuevas: tamaño, profundidad, digest, duplicados y capacidad
rechazada antes de tocar recursos. Con instalador Linux: **23 passed (grupo)**
en `/tmp/lanctl-inventory-bounds.log`. Ruff/formato, catálogo e higiene comprobados;
sin nuevos textos. P72 sigue parcial: esto no implementa eliminación completa,
no concede confianza elevada al manifiesto y no prueba todas las carreras Windows.

### P115 — pasada final sobre la última instantánea (04/11, inicio 05:18 Madrid)

Tras los ajustes posteriores de P97 y del inventario se inicia una pasada nueva,
sin reanudar prefijos: los 162 archivos en serie, con Node habilitado para la
regresión frontend y los mismos umbrales de memoria/tiempo. Estado y logs en
`/tmp/lanctl-final-validation/`. Incluye la fixture CJS en la huella de fuentes.
No se modifica código ni pruebas durante la pasada; resultado aún pendiente.
Controles globales finales correctos: Ruff/formato (601 archivos), idiomas
(2.514 claves), manifiesto, auditoría, catálogo (1.765 puntos), referencias,
higiene, diff y pip check. No navegador ni instalador real.

### P114/P115 — nuevo fallo y reserva virtual del allocator (04/11, 05:25–05:30)

La segunda pasada final se detuvo realmente en test_plugin_process_runtime.py,
tras 103 archivos correctos: `test_revocation_interrupts_callback_and_native_threads`
falló al activar con `RuntimeError: can't start new thread` (1 failed, 2 passed).
Log y estado se conservan en `/tmp/lanctl-final-validation/`; esa pasada **no se
presenta completada**. No se repite a ciegas para ocultarlo ni se aumenta el
presupuesto de memoria.

Sondeo controlado de los tres primeros casos, dos pares default/MALLOC_ARENA_MAX=1:
RSS de workers aproximadamente 24 MiB; VmPeak default **130.552–130.568 KiB**,
muy cerca del límite de dirección virtual de **131.072 KiB (128 MiB)**. Con una
arena, pico **65.012–73.224 KiB**. Esas cuatro ejecuciones pasaron: identifican
una reserva transitoria y su reducción, **no reproducen por sí solas el fallo**.
Datos previos: `/tmp/lanctl-p114-memory-probe-before.json`.

Mitigación de consumo medido: solo dentro del worker Linux, antes de iniciar
hilos, mallopt(M_ARENA_MAX,1) limita arenas de glibc. No modifica el entorno del
padre ni el RLIMIT_AS del manifiesto; otras libc conservan su allocator. Puede
incrementar contención de malloc entre hilos; no se afirma rendimiento idéntico.
Parámetro y firma contrastados con malloc.h local y el
[manual de glibc](https://sourceware.org/glibc/manual/latest/html_node/Malloc-Tunable-Parameters.html).

El primer ajuste omitió importar ctypes; Ruff y pruebas lo detectaron antes de
entrega y se corrigió. Después: **58 passed (6,52 s)** en
`/tmp/lanctl-plugin-allocator-validation.log`. Dos regresiones prueban que el
presupuesto sigue exactamente en 128 MiB con/sin soporte de mallopt. Cuatro
sondeos posteriores pasan, con VmPeak máximo **73.228 KiB** incluso sin variable
de entorno: `/tmp/lanctl-p114-memory-probe.json` y su log after.

P114 sigue abierta: la presión de dirección virtual es una hipótesis compatible
con los datos y se mitiga su reserva medida, no se declara causa única de todas
las fallas de hilo ni del OOM global de ChatGPT. Se inicia una última pasada
nueva completa por archivos en `/tmp/lanctl-final-allocator-validation/`, sobre
fuentes congeladas. Su resultado todavía no se anticipa.

### P115 — última instantánea validada, sin reanudar prefijos (04/11, 05:34)


No hubo parada por el supervisor ni aumento de límites para obtener verde.
La evidencia es de procesos separados: no acredita orden/estado compartido de
una suite monolítica, Windows, instalables o carga sostenida. P114 conserva la
investigación causal y P115/P32 la certificación pendiente. P98/P99 y P71/P72
siguen explícitamente parciales; el provisional no se activa automáticamente.
La lista conserva **36 entradas abiertas** tras cerrar P110, P112 y P113 en
fuentes. No hay commit, push, fusión, release ni instalable nuevo.

## Cierre de la tanda nocturna (04/11/2026, antes de las 06:00 Madrid)

Desde las 05:40 no se inicia implementación nueva. Pasadas y procesos propios de
prueba terminados; supervisores verificados inactivos. Automatización de esta
tanda eliminada mediante la app a las 05:45 aproximadamente: no habrá reanudación
automática al día siguiente. No se detienen procesos persistentes del usuario.


Las correcciones de P107/P108/P109/P111 anteriores se conservan. Código y
resultados guardados en la rama temporal codex/p107-import-concurrency, sin
commit, push, merge o release. No se ha sustituido el programa instalado por un
binario nuevo. El detalle de la última pasada correcta y el fallo previo están
arriba; ninguna de las tareas parciales se presenta como terminada.


## P119 — selección compartida de interfaz al arrancar (04/11/2026)

Solicitud actual del usuario: continuar con la siguiente tarea del backlog.
Sustituye para P119 la indicación original de solo registrar. Se conserva el
árbol local existente; no se modifican ramas estables ni se publica nada.

`coordinated_launcher` resuelve la preferencia implícita para los seis launchers
antes de registrar sesión; elimina el caso especial de TUI implícita de LANIP.
Valores ausentes o inválidos usan CLI; comandos y modos explícitos no cambian,
igual que ayuda/versión y reentrada del mismo launcher. Ayudas inglés/español
y documentación de interfaces, presentación y configuración actualizadas.

Validación secuencial por la presión de memoria del equipo: 126 pruebas nuevas
del adaptador, con rutas simuladas, seis launchers, tres modos, valores inválidos
y ausentes, comandos, servicio foreground, bypass y reentrada. Pruebas existentes
`test_backlog_startup.py` y `test_interface_preferences.py`: 70 correctas y 360
subpruebas. No son pruebas de ventanas reales ni de binarios instalados.

P119 permanece parcial: falta integración de accesos genéricos/terminal, política
de no instalada coordinada con P117 y certificación nativa Windows/Linux.
No se generan instaladores. Idiomas y referencias CLI/web regenerados; catálogo
de errores regenerado por desplazamiento de líneas, sin nuevos IDs ni puntos.

Controles finales del bloque: Ruff y formato de los cuatro Python afectados,
2514 claves por idioma, referencias CLI/web, catálogo de 1765 puntos, higiene
y `git diff --check` correctos. Casos adicionales verifican argv del ejecutable,
reutilización de existente y fallo de lectura de configuración con su origen.
No se ejecuta suite completa ni pruebas nativas por este cambio acotado.


## P118 — servicio inicial de accesos Linux (04/11/2026)

- Alcance autorizado: siguiente tarea tras P119; servicio interno compartido,
  sin cambiar preferencias, proyectos, credenciales ni instalación del equipo.
  Se conservó el árbol previo limpio en `codex/p107-import-concurrency`.
- `src/lanctl/core/shortcuts.py`: planificación separada de publicación;
  `.desktop` con escape de valores y Exec según
  https://specifications.freedesktop.org/desktop-entry/latest/exec-variables.html
  y https://specifications.freedesktop.org/desktop-entry/latest/value-types.html.
  Solo seis launchers y tres switches explícitos; sin comandos de shell libres.
- Archivo completo y ejecutable antes de publicarlo mediante enlace duro en el
  mismo directorio. Colisiones, incluidos symlinks, se rechazan sin sustituir.
  Los errores originales de archivos/permisos se propagan; no hay elevación.
- Idiomas: sin interfaz pública nueva; códigos técnicos internos únicamente.
  El futuro adaptador debe traducirlos y conservar su origen. No se cambiaron
  parsers, IDs públicos, configuración, dependencias ni catálogos de idioma.
- Hallazgo: Gio rechaza ejecutables con `%` incluso con escape `%%` aceptado
  por el validador; el servicio rechaza estas rutas expresamente. No se ocultó
  el fallo ni se declaró compatibilidad. `=` también se rechaza según norma.
- RAM disponible inicial 492 MB y swap llena: pruebas ligeras secuenciales;
  sin suite general, builds ni procesos de implementación en segundo plano.
- Controles finales: Ruff y formato de ambos Python correctos; catálogo de
  errores regenerado y verificado (**1773 puntos**); referencias CLI/web e
  higiene correctas; `git diff --check` limpio. Sin commits, push ni releases.

## P118 — adaptador CLI Linux (04/11/2026)

- `lanctl shortcut` disponible en el parser raíz: vista previa sin escritura;
  `--create` confirma la creación sin sobrescritura ni preguntas bloqueantes.
  Opciones: launcher, modo explícito, nombre, distribución, destino, directorio
  de trabajo e icono. No admite argumentos libres ni modifica proyectos.
- Nuevas ayudas, resultado y error general en fuente bilingüe; excepción
  conservada con origen `LANCTL.Suite.Shortcut.Create`. Recursos y referencias
  CLI/web regenerados, Clink actualizado. Sin cambios de IDs públicos del Core.
- Ruff y formato correctos. Catálogo de errores regenerado/verificado: 1778
  puntos. Catálogos de idioma (2526 claves por idioma), recursos de instalador,
  auditoría de idiomas, referencias e higiene comprobados. Se regeneró la
  auditoría al quedar obsoleta por los nuevos consumidores y números de línea.


## P92 — propuesta escrita de iconos por tema (04/11/2026)

Trabajo documental de bajo consumo en `codex/p92-icon-theme-proposal`.
Se conservaron todos los cambios locales preexistentes, incluidos P118 y sus
recursos de idioma. Sin cambios operativos, de recursos gráficos o de datos.

- Entrega: `ICON-THEME-PROPOSAL.md`, variantes A/B, recomendación, límites de
  compilación/sistema y coordinación con P116/P71/P72. P92 sigue abierta para
  decisión y muestra visual. P116 no se declara implementada.
- Cálculo sRGB mediante biblioteca estándar sobre los cinco presets: el verde
  fijo ofrece 1,26:1 sobre fondo claro y 12,63:1 sobre su placa; acentos propios
  de los presets superan 5:1 contra fondo y superficie. No certifica todos los
  estados, plugins, trazos, accesibilidad o plataformas.
- Idiomas, catálogo de errores, IDs, persistencia y permisos: no aplica cambio,
  al tratarse de documentación sin textos operativos nuevos.
- Pruebas funcionales/suite general: no ejecutadas; sin cambios de código.
  Referencias CLI/web (`--check`), higiene y `git diff --check`: correctos.
  Referencia web regenerada para incorporar el documento nuevo.

## P118 — adaptador Windows en fuentes (04/11/2026)

- WScript.Shell mediante Windows PowerShell del sistema (sin búsqueda en cwd o
  PATH), script fijo y JSON ASCII por stdin. Sin interpolación de rutas en código
  ni elevación. Referencia del mecanismo:
  https://learn.microsoft.com/en-us/troubleshoot/windows-client/admin-development/create-desktop-shortcut-with-wsh
- COM guarda en carpeta temporal del destino. Readback verifica destino,
  argumentos y cwd; solo después se publica mediante rename Windows, que rechaza
  destinos existentes. Fallos de permisos, proceso, timeout o ausencia de salida
  conservan su excepción; no publican un archivo parcial y limpian temporales.
- `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q
  tests/test_shortcuts_windows.py`: **39 passed, 1 skipped**. Matriz 6×3 de
  planificación, iconos/cwd/destino, nombres inválidos, transporte JSON separado
  del script, limpieza ante error/timeout y colisión sin invocar PowerShell.
  La prueba omitida ejecuta COM y verifica un link real únicamente en Windows.
- Controles finales: Ruff y formato correctos; catálogos inglés/español (2536
  claves), recursos del instalador y auditoría de idiomas verificados; catálogo
  de errores regenerado/verificado (1799 puntos), referencias CLI/web e higiene
  correctas; `git diff --check` limpio. Las fixtures de accesos Linux quedan
  marcadas por plataforma para no simular ejecutables Linux en CI Windows.
  Sin build, commit, publicación ni procesos propios pendientes.

## Revalidación P118 y orden operativo (04/11/2026)

- Estado previo: implementación Windows parcial y 39 pruebas locales correctas;
  se revalida el árbol actual, no se dan por vigentes automáticamente los pases
  históricos de adaptadores previos a conectar el despacho Windows.
- Fallos: `test_gio_preserves_special_executable_path` agota 5 s;
  `test_form_preview_confirmation_and_cancel_without_browser` agota 10 s y
  stderr de Node contiene `Fatal process out of memory: SegmentedTable`.
  El límite virtual heredado impide las reservas de V8: fue una elección
  incorrecta para esta prueba y no se repetirá así. No confundir esta evidencia
  con prueba de un fallo del formulario. La causa del timeout Gio no queda
  aislada; requiere repetir con recursos adecuados. No se amplían timeouts ni
  se eliminan casos para obtener un pase artificial.
- Ambos subprocess.run terminaron tras timeout; el proceso pytest finalizó con
  código 1. RAM final 121 MiB disponibles, swap llena. No se lanzan nuevos
  procesos de prueba. No se cierran procesos ajenos para ganar memoria.
- Backlog conserva P118 parcial y resultados fallidos explícitos. Se añade orden
  operativo separado del orden cronológico: puente/contexto, provisional/cierre,
  instalador seguro, integridad/disponibilidad y después accesos/componentes e
  idiomas/diseño según dependencias. P40/P42 mantienen categoría especial.
- Solo documentación en este bloque posterior a la revalidación; no cambian
  código, idiomas, puntos de error, parsers ni artefactos. No hay build, commit,
  push ni publicación. El objetivo de gestión y las tareas pendientes continúan.

## P90/P88 — preparación del recorrido nativo por launcher (04/11/2026)

- El JSON de resultado diferencia `crossWindowChecked`, `settingsChecked`,
  `scanChecked` y `closeDecisionsChecked`. Las dos últimas son False: el smoke
  no comprueba esos recorridos y no debe presentarse como cierre total de P90.


Matriz que falta ejecutar con recursos adecuados:

| Recorrido | Herramienta/cobertura disponible | Estado de este corte |
| --- | --- | --- |
| Arranque y project_state sin VLF en cada launcher | Smoke con --launcher, seis ejecuciones separadas | Preparado; no ejecutado |
| Rechazo de contexto obsoleto y destino RPC privado | Smoke por launcher, mantiene las guardas | Preparado; no ejecutado |
| Cambio entre dos VLF y convergencia de seis ventanas | Smoke sin --launcher | Conservar ejecución conjunta; pendiente |
| Apertura de ajustes LANCTL | Smoke LANCTL o conjunto | Preparado; no ejecutado |
| Escaneo nativo sin VLF y con proyecto | No lo cubre este smoke | Pendiente |
| Guardado/reapertura con datos y cambios pendientes | Cobertura parcial de guardado en smoke conjunto | Completar recorrido nativo |
| Cierre con guardar, descartar y cancelar; último propietario | No lo cubre este smoke; coordinar P98/P99 | Pendiente |


## Revisión de estado y revalidación dirigida — 05/11/2026

Árbol limpio al inicio; rama y fuentes conservadas. Se revisaron las reglas,
backlog, código y evidencias antes de actualizar estados. La cuota aplicable
Codex tenía 97 % restante; RAM disponible inicial ~2986 MiB y swap vacía,
frente a la presión documentada del 04/11. Todas las ejecuciones fueron
secuenciales, con datos temporales, sin escaneo de red ni modificaciones sobre
instalaciones, proyectos o procesos del usuario.


Resultado de gestión: 39 entradas abiertas (35 P, tres REF y una visual), sin
cierre de casillas. Se actualizan P98/P99 de «pendiente» genérico a integración
pendiente con base de servicios y P114 a mitigación con investigación pendiente.
P118 conserva el fallo histórico pero su última selección está verde con la
omisión Windows. P90/P88 conservan explícitamente los recorridos que faltan.
No se cambia código, idiomas, parsers ni puntos de error de producto; no requiere
regeneración de catálogos. Sin build, commit, push ni publicación.

## P90 — bloqueo al cerrar desde RPC nativo corregido (05/11/2026)

Solicitud: continuar con el siguiente elemento según la prioridad vigente,
P90. Se mantienen P98/P99 y la certificación como alcances separados. Trabajo en
`codex/p90-native-close-handshake`, creada desde la rama de desarrollo vigente,
sin modificar ramas estables ni descartar los cambios documentales previos.

### Reproducción y diagnóstico

- La primera comparación de todo el ZIP falló porque HistoryWriter añade
  eventos a logs/ y actualiza updated/contentHash/checksum aunque el inventario
  siga sin guardar. Se inspeccionaron las diferencias antes de ajustar la prueba:
  ahora conserva toda la comparación de datos y metadatos estables, permitiendo
  únicamente historial y sus hashes/fecha. No se eliminó la validación de datos.
- Guardar y descartar podían cerrar la ventana y conservar correctamente los
  datos, pero dejaban vivo un hilo no daemon. Timeouts propios acotaron las
  reproducciones (90 s inicialmente, 25 s al confirmar); el resultado completo
  fue fallo/124, no un pase por imprimir un JSON temprano.


### Cambio final

- Errores traducidos en español/inglés y diagnóstico original preservado en
  el estado de error. Tokens/contexto/hilos no se guardan en configuración ni
  VLF. Un contexto obsoleto, ticket ajeno/reutilizado, hilo no confirmado o
  guardado fallido no cierra la ventana. Reintento con preparación nueva.
- Los cuatro launchers especializados restauran _closing si destroy falla;
  regresión parametrizada confirma error con origen y reintento correcto.

### Evidencia final

- Save confirma datos al reabrir; cancel confirma ventana abierta, datos del VLF
  y workspace pendiente; discard confirma VLF conservado sin el elemento pendiente.
  No se ejecutan save/discard nativos en launchers que no ofrecen esa decisión.
- El aviso `Release of profile requested but WebEnginePage still not deleted`
  aparece en algunas salidas 0; permanece como observación independiente P115.
  No se ocultó ni se declara resuelto por eliminar el bloqueo RPC.
- Sin build, instalación, commit, push ni publicación. Datos y procesos de prueba
  propios; no se detuvieron procesos ajenos. Casillas abiertas sin cerrar.

- Refuerzos finales del mismo protocolo: recibo caducado sin reemplazo,
  decisiones restringidas por launcher, recibos Unicode/malformados y operación
  de proyecto ocupada. La adquisición de la guarda es no bloqueante; no espera
  indefinidamente detrás de otro trabajo ni fuerza cierre. Tras estos cambios
  se repite guardar y descartar LANIP con código 0.
- El HTML compartido referencia native-close.js: HTTPS sirve únicamente ese
  archivo adicional con MIME fijo. Regresión TLS local confirma 200 y cabeceras
  correctas; prepare_native_close sigue rechazado como RPC remoto. No se amplía
  la lista de operaciones ni los permisos remotos.
- Controles finales: Ruff y formato de los 11 Python modificados correctos;
  sintaxis de los cuatro JavaScript de cierre comprobada con Node; catálogos
  inglés/español (2539 claves), recursos de instalador y auditoría de idiomas
  verificados; errorList regenerado/verificado (1809 puntos), referencias CLI/web,
  higiene y `git diff --check` correctos. No quedan ejecuciones propias pendientes.


## P94 — formato de las opciones de idioma confirmado (05/11/2026)

- Preferencia explícita del usuario: nombre nativo seguido del código entre
  paréntesis, conforme a English (en) y Español (es), también para idiomas nuevos.
- La implementación ya genera cada etiqueta con native_name y code. La
  regresión existente de settings_window comprueba en/es/fr con ese formato;
  no se necesita cambiar ni duplicar el generador.
- Consulta real de available_languages(), con validación de los catálogos
  distribuidos y sin instalación: devuelve exactamente English (en) y
  Español (es). Registrado el criterio en P94; sin cambios de código o
  recursos de idioma, sin alterar el idioma seleccionado ni crear otra tarea.

## P90 — puente de escaneo y recuperación con datos existentes (07/11/2026)


- `FIXTURE=project`: salida 0. Botón real, RPC, CLI y persistencia: inventario
  visible, controles recuperados, proyecto seleccionado conservado y guardado
  comprobado al reabrir el workspace del VLF temporal.
- `FIXTURE=no-project` y `FIXTURE=project`, ambos con `--scan-failure`:
  salida 0. Se refuerza el arnés con un elemento manual preexistente para que la
  conservación de datos no se compruebe solo sobre un inventario vacío. Compara
  todos los elementos antes/después; con proyecto compara también el contenido
  del VLF. Muestra la causa original y recupera los controles y estado del escaneo.
  Ambas variantes pasan tras añadir esas comprobaciones.
- Solo se sustituye el descubrimiento de hardware por resultados/fallo
  controlados: `scanBridgeChecked=true`, `scanChecked=false`. No se sondea la
  red del usuario ni se modifica MyHome1 o su configuración.
- Una ventana/proceso cada vez, límite externo de 45 segundos (ninguna ejecución
  lo alcanza). RAM disponible antes: 2562 MiB; después de los tres primeros
  recorridos: 2979 MiB; swap usada 0 en ambas lecturas. Estas observaciones no
  equivalen a medir el pico de RAM. Sin builds ni suite completa.
- Ruff check y format del arnés correctos; `git diff --check` correcto.
- Pendientes: escaneo físico, varios propietarios/cierre, integración provisional
  P98/P99, Windows, gesto X, revisión visual y distribución. Sin cambios en
  contratos públicos, recursos de idioma o puntos de error del producto.


- Guardar/descartar confirman cierre nativo de LANIP y VLF reabierto con los datos
  esperados. LANMON sigue abierto y su RPC de estado responde, sin cambios de
  proyecto; se comprueba también `state.projectContext[0]` en la página del par.
- Cancelar mantiene ambas ventanas, el VLF original y el workspace pendiente.
- El arnés drena hilos nuevos no daemon y cierra sus propias ventanas antes de
  terminar. No se alcanza el timeout ni se fuerzan procesos ajenos.
- RAM disponible antes: 3001 MiB; tras los primeros tres recorridos: 3008 MiB;
  swap usada 0. No es medición de pico. Dos ventanas por ejecución, sin builds.
- Ruff check/format del arnés y `git diff --check` correctos. No se modifican
  cadenas, errores del producto, parsers o contratos; no requieren regeneración.


## P98/P99 — descubrimiento compartido del entorno provisional (07/11/2026)


Verificación: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout --kill-after=5s 45s
.venv/bin/python -m pytest -q tests/test_shared_provisional.py
 tests/test_provisional_owners.py tests/test_provisional_workspace.py`:
**22 passed en 0.71 s**. Incluye regresiones de guardado/cancelación previas.
Ruff check y format de ambos archivos correctos; catálogo de errores regenerado
y comprobado (1813 puntos), auditoría de idiomas regenerada y comprobada,
catálogos bilingües (2539 claves), referencias CLI/web, higiene y diff check
correctos. Se reutilizan INVALID/BUSY de los recursos de idioma existentes;
se conservan excepciones originales. Sin nuevos IDs públicos versionados.

RAM disponible inicial 3003 MiB y final 3008 MiB; swap usada 0, sin medición de
pico. Rama de desarrollo existente y cambios locales ajenos conservados.
Sin commit, push, publicación, instalables ni operaciones sobre datos personales.


## P98/P99 — preferencias sin persistir rutas privadas del borrador (07/11/2026)

Fallo reproducido con datos temporales: guardar `timeout` desde
`provisional_operation` copiaba `credentials`, `log` y `programLog` del borrador
al documento global. La primera regresión falló en `credentials`, confirmando
la contaminación; las rutas de PROJECT_KEYS ya tenían protección.

`prepare_config_save` conserva ahora las rutas globales vigentes de esos tres
campos cuando no hay edición expresa en la operación provisional. Se compara
contra el contexto operativo, también después de un primer guardado cuando el
snapshot ya incorpora un project_base limitado a PROJECT_KEYS. No se amplía
PROJECT_KEYS globalmente ni se cambia el ámbito de otros proyectos.

Dos regresiones en `tests/test_shared_provisional.py` verifican guardados
repetidos, persistencia de la preferencia solicitada, conservación del contexto
del borrador, cambios globales externos y edición expresa de una ruta global.
Todos los archivos se crean en directorios temporales.

`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout --kill-after=5s 45s .venv/bin/python
-m pytest -q tests/test_shared_provisional.py tests/test_provisional_owners.py
 tests/test_provisional_workspace.py tests/test_project_sync.py`:
**43 passed, 1 skipped en 2.65 s**. Ruff check/format de archivos afectados
correctos. Catálogo de errores regenerado/comprobado: 1814 puntos, sin nuevos
puntos de error ni mensajes visibles. Catálogos de idiomas (2539 claves),
auditoría, referencias CLI/web e higiene correctos. Sin cambios de contrato,
parsers o formatos persistentes. No se ejecuta suite completa ni compilaciones.

P98/P99 sigue parcial: falta activar el entorno desde las ventanas, coordinar
trabajos de fondo, transición a VLF y cierre nativo del último propietario.
Esta prueba de configuración no certifica esos recorridos ni los instalables.
No se modifican datos personales ni se publica o integra código.

## P99 — invalidación de una decisión anterior de cierre (07/11/2026)

Se reprodujeron dos fallos con datos temporales: tras preparar «descartar»,
volver a consultar devolvía needsDecision, pero permitía confirmar el cierre;
intentar guardar en un destino existente fallaba, pero conservaba igualmente
la autorización anterior de descarte. Las dos regresiones fallaron inicialmente
porque complete_provisional_close no rechazaba la confirmación.

prepare_provisional_close elimina ahora resolution, savedHash y savedProject
al procesar una nueva decisión, antes de resolverla o iniciar un guardado.
El fallo de guardado no restaura una autorización obsoleta. Las pruebas verifican
que la confirmación se rechaza, se puede cancelar y continuar con el inventario
intacto; el archivo existente tampoco se altera.


Ruff check y formato correctos. Catálogo regenerado/comprobado, 1814 puntos;
se mantienen errores y traducciones existentes. Referencias CLI/web, higiene y
catálogos bilingües (2539 claves) correctos. La auditoría de idioma detectó su
informe generado desactualizado; se regeneró y pasó --check. Sin cambios de
contrato público, parsers o formatos persistentes. Solo datos temporales.

P99 permanece parcial: esta corrección protege el protocolo de servicios;
no acredita todavía conexión a ventanas, cierre nativo del último propietario,
Windows ni instalables. No hay publicación, commit ni datos personales alterados.

## P99 — integridad del VLF al confirmar el cierre (07/11/2026)

Dos regresiones reprodujeron que, tras guardar correctamente el borrador,
eliminar o sustituir el VLF permitía confirmar el cierre igualmente. Se
comprobaba el hash del borrador, pero no la supervivencia del archivo guardado.

save_provisional_project calcula ahora savedFileHash del archivo exacto dentro
de su guarda de almacenamiento, después de verificarlo y reabrirlo. La reserva
de cierre conserva esa huella junto a savedProject. complete_provisional_close
la compara antes de retirar el propietario; archivo ausente conserva OSError
original y archivo cambiado usa el error traducible SAVE_MISMATCH existente.
Una nueva decisión elimina también esta huella. Reservas anteriores sin ella
se rechazan de forma conservadora y pueden cancelarse. Campo opcional añadido
al estado interno de cierre; no cambia el formato VLF ni IDs públicos.

El cálculo usa lecturas de 1 MiB, sin cargar el archivo completo en RAM.
Las pruebas verifican ambos fallos, cancelación y posterior acceso al inventario
intacto, en directorios temporales. Los cierres con VLF intacto siguen cubiertos.

`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout --kill-after=5s 45s .venv/bin/python
-m pytest -q tests/test_provisional_owners.py tests/test_shared_provisional.py
 tests/test_provisional_workspace.py tests/test_project_sync.py`:
**47 passed, 1 skipped en 2.68 s**. Ruff y formato correctos. Catálogo de errores
regenerado/comprobado: 1815 puntos. Auditoría de idiomas regenerada/comprobada;
catálogos bilingües, referencias CLI/web e higiene comprobados.

P99 sigue parcial por integración de ventanas/cierre nativo. Esta comprobación
no garantiza que otro programa no altere el archivo después de confirmar, ni
certifica Windows o instalables. No se ejecutan builds ni suite completa, no se
publica código ni se modifican datos personales.

## P99 — validación previa separada de la confirmación (07/11/2026)

El adaptador nativo necesita detectar un fallo antes de destruir su ventana;
la validación hasta ahora solo estaba disponible al completar el cierre, que
retira al propietario. Se extraen las comprobaciones a _validate_close y se
expone validate_provisional_close para comprobar preparación sin finalizar.
Ambas fases comprueban propietario registrado en el borrador, reserva/token,
estado no cerrado, guardado no en curso, decisión y coherencia de los datos/VLF.
La confirmación final vuelve a comprobar todo antes de retirar al propietario.

Regresiones: preflight repetido mantiene idénticos metadatos y reserva; rechaza
una decisión no preparada; permite cancelar y volver a operar si el cierre
nativo no se realiza; confirmación posterior completa correctamente. Las dos
regresiones de VLF ausente/sustituido comprueban ahora un preflight correcto,
la alteración posterior y el rechazo tanto del nuevo preflight como del cierre.

`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout --kill-after=5s 45s .venv/bin/python
-m pytest -q tests/test_provisional_owners.py tests/test_shared_provisional.py
 tests/test_provisional_workspace.py tests/test_project_sync.py`:
**48 passed, 1 skipped en 2.74 s**. Ruff check/formato correctos. Catálogo de
errores regenerado/comprobado (1815 puntos, mismos errores conservados con nuevo
emplazamiento); auditoría de idiomas regenerada/comprobada, catálogos bilingües,
referencias CLI/web e higiene correctos. Sin textos nuevos o cambios de VLF,
parsers, IDs públicos o configuración persistente.


## P98/P99 — enlace interno con el gestor de cierre nativo (07/11/2026)

NativeClose puede recibir en su atributo privado de host provisional un
ProvisionalClose con workspace, sesión, reserva, coordinador y decisión ya
resuelta. No es una entrada RPC ni crea o guarda proyectos por sí solo.
prepare rechaza una decisión distinta y captura el enlace junto al ticket;
receive lo consume, espera al hilo RPC, comprueba el contexto y valida el
borrador antes de ejecutar el cierre existente. Solo tras el evento closed
llama a complete_provisional_close. Rechazo, excepción o falta de confirmación
con ventana abierta cancelan la reserva; un error de cancelación se registra
con origen propio sin sustituir el error principal. Un reintento requiere
asignar una decisión nueva. Con enlace ausente se conserva el ciclo existente.

Cinco casos con coordinador y archivos temporales reales y eventos de ventana
simulados: cierre confirmado, rechazo del servicio, excepción al destruir,
cierre no confirmado y validación fallida. Comprueban propietario/reserva aún
presentes dentro del callback de cierre, retirada solo tras confirmación,
conservación del inventario y posibilidad de volver a operar tras fallo.
La prueba inicial falló por contar un aviso esperado de ausencia de historia
VLF durante el montaje; se reinicia ese contador antes de probar el cierre.

`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout --kill-after=5s 45s .venv/bin/python
-m pytest -q tests/test_native_close.py tests/test_provisional_owners.py
 tests/test_shared_provisional.py tests/test_provisional_workspace.py
 tests/test_project_sync.py`: **73 passed, 1 skipped en 2.90 s**.
Ruff check/formato correctos. Catálogo regenerado/comprobado: 1818 puntos;
idiomas/auditoría regenerada y verificada, referencias CLI/web e higiene correctos.
Sin textos visibles nuevos, IDs públicos o formatos persistentes nuevos.


Cuatro ejecuciones independientes, secuenciales y con salida 0:


Advertencias del entorno: Vulkan no disponible en offscreen y, en tres
recorridos, `Release of profile requested but WebEnginePage still not deleted`.
Los procesos finalizaron con salida 0 y sus comprobaciones pasaron; el aviso de
limpieza QtWebEngine queda pendiente, no se declara resuelto por estas pruebas.

Ruff check/formato, catálogo de errores (1835 puntos vigentes del árbol),
auditoría de idiomas e higiene correctos; no se introducen errores de producto,
textos visibles, formatos o contratos nuevos. Solo se añade un driver de pruebas
y documentación; no exige regenerar idiomas/referencias ni ejecutar suite general.
Sin builds, publicaciones, commits o modificaciones de datos personales.


## P128 — Guardar en LANRACK y LANWIRE (10/11/2026)

Rama temporal `codex/p128-launcher-save`, sin commit ni publicación. Se conservan
los cambios anteriores de web LAN/P100, los catálogos de prueba y todos los datos
personales. No se ha modificado ningún proyecto real para esta tarea.

- Corrección: botón HTML nativo visible para todos los launchers especializados,
  deshabilitado sin proyecto y con título traducido. Guardado con bloqueo de
  repetición, refresco y mensajes de resultado/error. El estado de guardado se
  mantiene separado del de edición de formularios para no dejarlo deshabilitado
  tras actualizar dimensiones. Se conserva el RPC compartido `project_call`,
  sus guardas de contexto y el servicio de guardado existente.
- Reutilizados `SAVE_PROJECT` y `NO_ACTIVE_PROJECT` en inglés/español; sin nuevas
  cadenas de presentación ni cambios en IDs públicos, permisos o formatos.
  Sin proyecto no se guarda en un destino implícito: botón deshabilitado; el
  flujo de cierre/guardado provisional P98/P99 mantiene su alcance pendiente.
- Regresiones en `tests/test_launcher_save.py`: guardado desde ambos adaptadores,
  reapertura en workspace independiente, cambio de altura de rack a 42 U,
  proyecto cambiado antes de guardar y fallo de escritura conservando el VLF y
  los cambios pendientes, con reintento correcto.


Validaciones y limitaciones del bloque:

- Una ejecución ampliada con todos los recorridos de navegador activados obtuvo
  74 correctas y un fallo de infraestructura en `test_project_sync.py`: requiere
  `channel="msedge"`, ausente en este equipo. No se cambió ni relajó esa prueba.


Cierre de verificaciones de fuentes P128:

- Regresión comprobada contra la regla de ocultación anterior: el recorrido
  LANRACK/inglés falla en `button.is_visible()`; restaurada la corrección,
  los ocho casos P128 pasan de nuevo (9,44 s).
- Revisada captura Chromium LANRACK/español a 780×560: botón Guardar proyecto
  visible en el pie, después de editar dimensiones; sin recorte del control.
- Ruff global y formato global: correctos (623 archivos). Catálogo regenerado y
  verificado (1835 puntos; incorpora también fuentes previas del checkout).
  Referencias CLI/web, higiene y `git diff --check`: correctos. Referencia web
  regenerada al actualizar el backlog. Sin cambios en fuentes bilingües, por
  lo que no se regeneran idiomas ajenos a la corrección.
- Suite completa no ejecutada en este bloque: validación centrada en los cuatro
  adaptadores y en persistencia/contexto físicos, más el recorrido de producción
  de los dos launchers afectados. Se conservan explícitos los límites nativos.


## P130 — menú contextual de unidades LANRACK (10/11/2026)

Añadido rack-unit-menu.js al host launcher.html y atributos de unidad/rack en
las elevaciones simple y con frentes. Clic derecho o Menú/Shift+F10 abren un
diálogo de acciones con botones accesibles: consulta de solo lectura, edición
del ocupante, creación en una U vacía y asignación de un elemento existente.
Asignar está deshabilitado en unidades ocupadas. El editor existente mantiene
la identidad del ocupante; las U de un elemento de varias unidades apuntan al
mismo ID. En la vista gráfica el frente completo comparte el destino.

wireNew admite un destino opcional de rack/U, excluye racks/cables y solicita
altura para crear directamente en esa posición. La asignación muestra ID y
ubicación actual y confirma origen/destino antes de trasladar. Se conserva el
ID y se reutilizan rack_element, la revisión del inventario y las validaciones
Core de ubicación: no se duplica lógica de colisiones ni se escribe por fuera
de sus transacciones. Los formularios de creación/asignación conservan contexto
proyecto/revisión para rechazar cambios concurrentes. Cancelar traslado mantiene
el formulario abierto con un aviso traducido y sin aplicar cambios.


Siete mensajes bilingües nuevos en la fuente, catálogos/fallback regenerados
(2572 claves por idioma). Ruff Python check/formato, catálogo de errores (1835
puntos, sin cambio de errores Python), auditoría de idiomas regenerada/comprobada,
referencias CLI/web e higiene correctos. Los errores JavaScript utilizan las
claves de idioma y el puente existente; no se inventan IDs públicos. No cambian
formatos persistentes ni se modifican datos reales. Sin builds, commits o push.


Comprobación adicional de persistencia compartida:
`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout --kill-after=5s 40s .venv/bin/python
-m pytest -q tests/test_physical_project_persistence.py`: **17 passed en 2.02 s**.
El shell del lote devolvió 1 porque la búsqueda posterior de procesos propios
no encontró coincidencias; pytest terminó correctamente. No quedaron procesos
Chromium/pytest de estas comprobaciones activos.

## P130/P78 — alta de bandejas y ocupación de varias U (10/11/2026)

Aclaración del usuario: los nuevos elementos y bandejas pueden ocupar varias U.
P78 ya está implementado en fuentes. Se mantiene el tipo tray y la validación
compartida; no se introduce un tipo de bandeja alternativo. El campo de altura
P130 ahora requiere entero positivo, mínimo 1, máximo 52; el backend comprueba
además límites del armario y colisiones de todo el tramo.

Ampliada la regresión Chromium en ambas vistas: crear una bandeja de 2 U en U10,
comprobar span=2 en el servicio y su representación (frente de 2 U o botones
U10 y U11 con el mismo ID); intentar otra bandeja de 2 U desde U8 libre pero
con U9 ocupada, verificar rechazo sin cambios; mantener el caso de sobrepasar
la altura del rack. La primera ejecución se detuvo al intentar cancelar bajo
el diálogo real de error: el test ahora cierra ese aviso antes de cancelar el
formulario, sin modificar el producto ni omitir validaciones.


## P130 — menú contextual junto al cursor (10/11/2026)

Por solicitud visual del usuario, las acciones de unidad dejan de usar el diálogo
centrado. Se presentan en un menú flotante anclado a clientX/clientY; con teclado,
a la unidad enfocada. Posición limitada al viewport, colores del tema, encabezado
rack/U, opciones verticales y Asignar deshabilitado en unidades ocupadas.
Se cierra al pulsar fuera, Escape, Tab, desplazar o redimensionar; flechas y
Home/End recorren las opciones activas. Restaura foco y elimina listeners mediante
AbortController. Las acciones abren los formularios existentes después de retirar
el menú. Sin nuevos textos ni cambios de servicios/persistencia.


## Registro de revisión pendiente de controles — P131 (10/11/2026)

A petición del usuario se añade P131, prioridad media, como revisión funcional y
visual de una selección de controles de los seis launchers. Incluye fichas,
grupos, ubicación/puertos, racks/unidades/bandejas, credenciales, monitorización
y distinción entre guardar ficha/proyecto. Los faltantes se coordinan con tareas
existentes; no se implementan controles ni se autorizan borrados en este bloque.

Se comprobó el backlog vigente: P130 ya está implementada en fuentes y mantiene
validación nativa pendiente. P131 conserva ese avance y no pide rehacerla.
Actualizados los contadores de entradas abiertas (48; 44 P). Cambio documental,
sin cambios en idiomas operativos, IDs, catálogo de errores o datos personales.

## P130/P78 — acceso a alojamiento desde el menú de bandejas (10/11/2026)

El catálogo ya incluye tray en Crear elemento y los registros tray/device.tray
no están excluidos de Asignar elemento existente. Faltaba llevar al menú nuevo
la acción Alojar dispositivo ya disponible en el editor anterior. Se extrae ese
formulario a physicalHostDevice y se reutiliza desde ambos puntos. La acción
contextual solo se ofrece en bandejas; reutiliza rack_element/wire_update y las
reglas de contención existentes. Sin nuevos textos, esquemas o errores Python.

Ampliación del test real de navegador: crear bandeja de 2 U, alojar router.gateway,
router.otg y switch.5ports mediante el menú, conservar IDs y comprobar tray en
cada registro. Los alojados aparecen en el inventario del rack con unidad 0,
por lo que no reservan U como montajes directos. La primera aserción del test
supuso erróneamente que no aparecerían en occupants; corregida al contrato real
(unit=0) sin alterar el producto para satisfacer esa expectativa.


## P130/P131 — tipo Switch, puertos reales y montaje en bandeja (10/11/2026)

Solicitud del usuario sobre el selector de alta física: separar categoría y
puertos, ofrecer combinaciones RJ45/SFP y reservar el montaje directo en U a
los equipos adecuados. Rama temporal `codex/rack-switch-port-profiles`; se
conservan los cambios locales previos y los proyectos personales no se modifican.

- Perfiles rackmount 12/16/24/48 RJ45; combinaciones 12+2, 16+2, 24+2/4 y
  48+2/4/6/8 RJ45+SFP. Los perfiles históricos conservan sus nombres y payloads.
  Las variantes nuevas añaden puertos Xn/SFPn reales, con medio y polaridad
  hembra, y un frente acorde. No se añaden puertos por cambiar solo un skin.
- `core/physical_placement.direct_mount_allowed` y `validate_location`:
  router genérico/OTG, switches pequeños 5/6/8 y frentes no rackmount no pueden
  asignarse directamente en U. Regla en almacenamiento, también para llamadas
  directas CLI/RPC. El flag visual rackmount no permite convertir router o switch
  pequeño en un perfil montable. Alojarlos en bandeja conserva ID, puertos y
  relaciones; no se recolocan ni migran silenciosamente datos existentes.
- Snapshots físicos publican capacidad `directMount`; Asignar desde U filtra los
  equipos no montables y la ficha deshabilita montaje interior para ellos.
  Se mantienen el control de revisión/contexto, el guardado VLF y las reglas
  de altura/colisiones existentes. P130 no se da por certificada en instalables.
- Un fixture anterior que montaba directamente un switch de cinco puertos se
  cambia a su perfil rackmount de doce, manteniendo las aserciones originales.
  La nueva regresión negativa comprueba expresamente el rechazo del de cinco.
  El recorrido histórico de creación usa ahora tipo Switch + perfil, conforme
  a los dos controles nuevos; no se eliminan sus aserciones de conexiones.

Validación dirigida:

- Servicios/topología, ubicaciones, creación, skins, launchers y dimensiones:
  101 correctas, 7 omitidas en la primera selección.
- Perfiles y restricciones, menú P130 (ambas vistas), guardado P128 y nuevos
  selectores español/inglés con Chromium y backend real: **34 correctas**
  (20,48 s), incluida prueba que impide eludir la clasificación mediante skin.
- Reapertura de 24 RJ45 + 4 SFP conserva 28 puertos y conexión en SFP1.
  Rechazo atómico de alta/reubicación directa de router, OTG y switches 5/6/8;
  alojamiento posterior en bandeja conserva identidad y puertos.
- Captura del formulario español inspeccionada: tipo y configuración separados,
  24 RJ45 + 4 SFP, altura U, explicación de bandeja y botones visibles.
- Fuentes bilingües, catálogos, bundle y fallback regenerados. Catálogo de
  errores regenerado (1836 puntos). Auditoría P100 regenerada/comprobada.
  Ruff y formato global correctos (626 archivos). Referencia CLI comprobada;
  referencia web regenerada y comprobada; higiene y diff check correctos.


## Ampliación de combinaciones RJ45/SFP — P130/P131 (10/11/2026)

Continuación en `codex/rack-switch-port-profiles`, conservando cambios previos.
Al seleccionar Switch se muestran dos desplegables dependientes: tipo de
puertos (RJ45, RJ45+SFP, SFP) y cantidad/combinación. Selección exacta solicitada:
5 RJ45 simples (5/8/16/24/48), 15 mixtos (cada cantidad × 2/4/6 SFP) y seis
ópticos (4/8/12/16/24/48). No se guarda el estado auxiliar del selector como
un dato de inventario. `SWITCH_SELECTION` limita la selección nueva mientras
`SWITCH_PORT_PROFILES` mantiene perfiles antiguos aceptados sin reinterpretarlos.

Los perfiles mixtos de 5/8 RJ45 y ópticos de 4/8 SFP se clasifican conservadoramente
como sobremesa; no se ofrecen ni aceptan para montaje directo en U. La llamada
independiente conserva los 26 perfiles y permite alojarlos después en bandejas.
Se mantiene la regla anterior para router, OTG y switches pequeños, incluso
ante un cambio del flag visual rackmount. No hay migraciones de datos personales.

Se permite un máximo de 48 SFP en la apariencia existente (extensión compatible
del rango), tanto en validador como en editor. El frontal de solo SFP utiliza
el ancho central disponible en lugar del margen reservado a uplinks de switches
mixtos, evitando solapar 48 conectores en el pequeño espacio de uplinks.


## Distribución horizontal de cantidades RJ45 y SFP — 10/11/2026

Ajuste a la imagen indicada por el usuario: después de Tipo: Switch, una fila
con desplegable RJ45 a la izquierda y SFP a la derecha. Cada uno elige cantidad;
se retiran los controles de familia/combinación de la presentación anterior.

Sin cambiar servicios ni perfiles: RJ45 admite 0/5/8/16/24/48; con RJ45 > 0,
SFP admite 0/2/4/6. Con RJ45 = 0, SFP admite 4/8/12/16/24/48. El alta contextual
filtra los equipos no montables igual que antes. No hay opción 0+0 y el servicio
sigue recibiendo la identidad del perfil validado, no contadores auxiliares.
La fila usa dos columnas iguales, etiquetas vinculadas y navegación nativa.

Regresión Chromium ES/EN adaptada: posiciones y alineación izquierda/derecha,
anchura a 780 px, cantidades disponibles, alta de 24+4 y 0+48 con puertos reales,
frente de 48 SFP y desaparición de la fila al seleccionar otro tipo. Sin pruebas
sobre proyectos reales; se conserva la limitación nativa registrada antes.

Resultado de la distribución horizontal: 46 pruebas correctas (24,15 s),
captura española inspeccionada. Auditoría de idiomas, referencias, catálogo,
Ruff/formato, higiene y diff check correctos. Sin certificación de instalables.


### Creación de equipos rackmount por tipo (2026-11-10)

El formulario muestra cantidades RJ45/SFP solo para switches. Patch panel conserva
su preset de 24 puertos y los datos de identificación, sin controles de conexión.
Bandejas, servidores, tapas ciegas, paneles de ventilación, organizadores, peines,
regletas y SAI permiten indicar altura en U (1–52), validada contra el rack y
solapamientos. Los accesorios nuevos no generan puertos de red ni especificaciones
eléctricas inventadas; su frente usa la representación genérica existente.
El prefijo IDF ofrece sugerencias de los prefijos existentes y permite escribir otro.
Al crear desde una U, la clasificación predeterminada es interior del rack y permite
seleccionar entorno del rack; no aparece Connection Type, tampoco en servidores.
La creación independiente de equipos de red conserva su configuración de conexión.


Resultado del ajuste: 54 pruebas correctas en 23,86 s con Chromium, incluyendo
menús de U, guardado, controles ES/EN y ocho casos de ocupación de equipos.
Ruff, formato, idiomas, auditoría, errores, referencias CLI/web, higiene y diff
comprobados correctamente. Los dos casos del menú que antes intentaban cambiar
la altura del switch se actualizaron para seleccionar bandeja y seguir verificando
el rechazo de una altura que excede el rack.


### Desplazamiento de la posición al crear desde una U (2026-11-10)

La unidad inicial toma la U pulsada y se puede escribir o ajustar con botones
−/+ en pasos de una unidad. Un cuadro de solo lectura muestra el intervalo
contiguo ocupado (por ejemplo U5–U7 para 3 U). Cambiar tipo o altura recalcula el
intervalo. Los botones respetan los extremos del rack; las colisiones y alturas
fuera del rack siguen rechazándose por la validación compartida, sin mover ni
sobrescribir otros equipos. En clasificación entorno se ocultan y desactivan
los controles de U, conservando su selección si se vuelve a interior.
El guardado utiliza la unidad ajustada y no la U original del menú.


### Servidor configurable en creación (2026-11-10)

Servidor ofrece cantidad de puertos de red 1–6 (predeterminado 2), altura 1–4 U
(predeterminada 1) y, al final, clasificación, unidad inicial con −/+ e intervalo
ocupado. La altura seleccionada recalcula el intervalo. Cada cantidad genera
puertos LAN1…LANn reales con los valores del preset existente, sin inventar
velocidades ni PoE. El perfil histórico server.2ports conserva su contrato;
los perfiles de 1, 3, 4, 5 y 6 puertos son aditivos.


### Distribución compacta de tamaño y ocupación (2026-11-10)

El diseño actualizado sustituye las filas de unidad inicial e intervalo separado
por una sola fila: altura, +, intervalo ocupado y −. El intervalo es de solo
lectura; los botones desplazan la posición inicial, conservando la altura.
Servidor conserva altura seleccionable 1–4 U; el resto mantiene sus límites.
Para tipos de altura fija se muestra 1 U. Clasificación queda debajo y oculta
los controles de desplazamiento al seleccionar entorno del rack.


### Menú de bandeja: añadir y crear contenido (2026-11-10)

Clic derecho sobre bandeja ofrece «Añadir elementos existentes» y «Crear elemento
dentro de la bandeja». La segunda acción crea el IDF y su pertenencia en una sola
operación, sin asignarle U propias. Ambas conservan el contexto de proyecto.
La selección existente muestra equipos pequeños (directMount falso) cuya altura
no supera la bandeja. La creación ofrece router, OTG y switches de sobremesa,
filtrando los perfiles rackmount. El Core rechaza alojar equipos más altos que
las U reservadas y reducir una bandeja por debajo de su contenido; los rechazos
conservan la base. No hay dimensiones métricas ni límite numérico de capacidad
definidos en el modelo: no se afirma validar anchura/profundidad o espacio total.
La pregunta sobre un límite adicional concreto queda abierta al usuario.


Resultado: 80 pruebas correctas en 26,75 s, incluidas las pruebas de ubicación
física, perfiles, menú de bandeja y guardado. Ruff, formato, catálogos, referencias,
auditoría de idiomas e higiene comprobados.

## P134 — variantes mixtas RJ45 + SFP (12/11/2026)

Tras aceptar la comparativa previa, el usuario solicita revisar perfiles mixtos.
Se sustituye la reserva fija de 100 unidades SVG para SFP por espacio calculado
según sus columnas y una separación de 22 unidades. El bloque RJ45 se adapta
al ancho restante sin entrar en la zona de rótulos; SFP conserva dimensiones
legibles en 2/4/6/8 conectores. También se respeta el ancho de sobremesa.
No se alteran perfiles, conectores de datos ni conexiones.


## P133 — selector vacío, alta en bandeja y traslado seguro (12/11/2026)

Revisión del árbol actual: el backend ya expone directMount y el selector
physicalHostDevice admite elementos con directMount=false y altura compatible.
El menú contextual ya tenía un alta independiente. Se reproduce otro hueco del
recorrido: el formulario de elementos existentes queda vacío sin explicación
ni acceso al alta cuando todavía no hay routers/OTG/switches creados. Esto no
prueba que sea la causa exacta del informe en su versión/proyecto real.

Corrección: formulario de existentes con ayuda bilingüe y botón Crear elemento
dentro de la bandeja; selector vacío deshabilitado y sin guardar una selección
inexistente. physicalCreateInTray se reutiliza desde ese formulario y el menú,
con proyecto/revisión capturados. El traslado de un equipo situado en otra
ubicación pregunta origen/destino, permite cancelar y aplica rack_element con
la revisión capturada, conservando validación de altura y montaje existente.
No se relajan los filtros de montaje para permitir equipos incompatibles.


Dos recursos bilingües añadidos; idiomas y recursos de instalador regenerados
y comprobados (2597 claves por idioma). Ruff check/formato, auditoría regenerada
y --check, catálogo vigente (1837 puntos), referencias CLI/web e higiene correctos.
Nuevos rechazos JS usan claves existentes y el puente de diagnóstico vigente;
no se añaden IDs de error paralelos ni cambia la persistencia/contrato público.


## P132 — PDU Schuko / IEC C13 (12/11/2026)

Implementado powerOutlets opcional {schemaVersion:1,type:schuko|iec-c13,count:1..24}
en el elemento PDU, conservando ID, ubicación, altura y puertos. Validación
compartida en core/power_outlets.py, aplicada por WireService y al leer la
base IDF: tipos/rangos/versiones inválidos fallan conservando su origen. La
creación antigua sin este campo sigue admitida; no se completa al leer ni al
editar otro dato. Sin migración destructiva o renumeración.

El formulario de alta PDU y el editor general permiten tipo y cantidad. Los
campos se ocultan/deshabilitan para otros tipos; metadatos solo se envían si
corresponden. Elementos antiguos ofrecen Sin especificar y no se modifican
implícitamente. Se elige la variante IEC C13 para identificar explícitamente
la toma femenina biselada, en vez de llamar IEC a cualquier formato.
Referencia primaria consultada para nomenclatura: SCHURTER,
https://catalogue.schurter.com/en/datasheet/typ_4785.pdf (IEC Connector C13).
Es representación esquemática, no plano de fabricación ni certificado eléctrico.

rackFace reconoce rack.pdu/device.pdu y dibuja tomas circulares con orificios y
contactos de tierra o receptáculos biselados con tres contactos; distribuye hasta
24 en dos filas dentro de la altura del elemento, reservando el área del rótulo.
Sin dato, muestra Sin especificar en lugar de inventar tomas. No crea conexiones
ni puertos de inventario. Primera inspección de captura detectó rótulo histórico
Blank panel: corregido para mostrar el nombre PDU aunque conserve esa skin.


`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout --kill-after=5s 40s .venv/bin/python
-m pytest -q tests/test_rack_skins.py tests/test_switch_port_profiles.py
 tests/test_physical_idf_database.py tests/test_physical_project_persistence.py`:
**94 passed, 6 skipped, 5 subtests passed en 4.76 s**.
Ruff detectó imports y variable sobrante en el test inicial: corregidos; check y
formato de cinco archivos afectados correctos. Cuatro recursos bilingües nuevos;
catálogos/fallback e instalador regenerados, 2601 claves por idioma. Catálogo de
errores regenerado/comprobado: 1839 puntos. Auditoría regenerada/comprobada,
referencias CLI/web, higiene y diff check comprobados.


## Switch existente sin puertos — 12/11/2026

Causa comprobada: la incorporación puntual de identidades LANIP conservó IDF,
nombre e IP como elementos genéricos con puertos desconocidos. Nuevo elemento
reserva otro IDF; no completa un registro existente. Se añade una acción en la
ficha LANWIRE/LANRACK para completar un elemento/switch sin puertos usando un
perfil real mediante wire_update/rack_element, conservando ID y ubicación.
No hay método RPC nuevo ni cambios de IDs públicos o formato persistente.
Se añade el perfil explícito 26 RJ45 + 2 SFP confirmado por el usuario.


Datos de MyHome1 corregidos con autorización del usuario: SW-01, IP terminada
en .253, pasa de elemento genérico a switch con 26 RJ45 y 2 SFP; se conservan
la ubicación elegida, datos lógicos y los demás registros físicos. Mismo número
de elementos, sin duplicar IDF. Copia previa en el directorio de respaldos del
usuario; guardado VLF forzado y verificado. Ningún dato personal se versiona.
La sincronización automática de futuras altas sigue pendiente.

## Skins de accesorios y deformación horizontal — 12/11/2026


## P134 — rack demasiado pequeño: escala legible y scroll (12/11/2026)

Causa reproducida en rackFitElevation: byHeight limitaba px/U para encajar el
armario completo y --rack-max-width reducía también su ancho proporcionalmente.
En un armario alto el resultado era un frontal demasiado pequeño. Con skins,
se escala por ancho, mínimo 52 y máximo 84 px/U; el armario alto usa scroll
vertical. La vista simple conserva su ajuste anterior. No se modifica geometría
de inventario, número de U ni preserveAspectRatio de los SVG.

Nueva prueba en test_rack_visual_review: rack real temporal de 52 U con switch,
mantener el ancho al reducir altura de ventana 1000→650, comprobar escala mínima,
scroll vertical, ancho >1000 en ventana 1440 y ajuste sin desbordamiento en 850.
Comprueba igualdad de escala X/Y del SVG y archivo IDF idéntico tras redimensionar.
El primer test intentó serializar DOMMatrix directamente y falló en su aserción;
se capturan explícitamente a/d, sin modificar el producto para ese supuesto.


## P78/P134 — bandeja oscura y skins de equipos pequeños (12/11/2026)

Solicitud: interior oscuro como el fondo para ver los dispositivos alojados.
El chasis de bandeja usa #101719, conserva orejas/reborde y deja de dibujar
ranuras de ventilación en su interior. rackTrayContents consulta relaciones
location.tray del inventario existente y compone miniaturas vectoriales dentro
del frontal, con nombre e IDF, tooltip completo e IP si existe. Distingue
router, OTG y switch por tipo/perfil, muestra conectores de registros reales
(hasta ocho por miniatura) y representa WLAN como símbolo sin socket RJ45.
No introduce puertos, telemetría o estados de conexión ficticios.

Distribución de hasta tres columnas y filas según altura de bandeja. Si el
contenido excede el espacio legible se muestra +N equipos; los demás siguen en
el inventario y las acciones de la bandeja. En vista simple conserva su resumen
de nombres; en la vista con skins se retira ese resumen duplicado, que restaba
ancho al SVG. No hay cambios en IDs, ubicación, persistencia o ocupación de U.

Prueba nueva: rack temporal de 8 U, bandeja de 2 U, router/OTG/switch de cinco
puertos alojados. Comprueba las tres miniaturas en el contenedor, cinco sockets
del switch, fondo oscuro, ausencia de ranuras, siete filas totales (solo la
bandeja consume dos U) y archivo IDF idéntico tras renderizar. Se inspeccionó
la captura p134-p135-review/tray-small-devices.png en las visualizaciones locales.
Dos intentos del test usaron inner_text sobre title SVG (solo válido en HTML);
corregido a text_content, sin cambios de producto para esa expectativa.


### Entrada óptica de compañía — 2026-11-12

Perfil aditivo `external.fiber-entry`, un puerto hembra FIBER, símbolo circular
verde/naranja y creación en LANWIRE. Política común de visibilidad exclusiva de
LANWIRE; el servicio LANRACK filtra tanto elementos como ocupantes sin filtrar
la base usada por mutaciones. Ubicación permitida independiente o entorno;
se rechaza montaje dentro del rack o bandeja. Se conserva `external.supply`.

Pruebas: `tests/test_provider_fiber_entry.py` verifica perfil, visibilidad para
cinco launchers incluso con IP, fibra compatible frente a cobre incompatible,
puerto ocupado y rechazo atómico, persistencia VLF tras reapertura, ocultación
LANRACK, creación gráfica ES/EN, símbolo de dos círculos con un solo puerto y
cadena de fibra → OTG → gateway → RJ45 25 del switch. Capturas revisadas.


Ruff pasa en los archivos de este ajuste. La comprobación global detectó dos
UP034 en `src/lanctl/apps/ip/interfaces/cli/commands/group.py`, modificado por
otro trabajo concurrente; no se corrige dentro de este ajuste. Se regeneran
idiomas, auditoría, errores y referencia web y se comprueban referencias e higiene.
Los proyectos personales modificados se mantienen fuera de Git.

## P127 urgente — asignación de grupos a elementos sin MAC (12/11/2026)


Corrección: Group conserva members por MAC y admite member_ids como atributo
aditivo (JSON memberIds + membershipSchemaVersion=1, solo si hay IDs). Los
registros antiguos conservan su serialización. Se valida la versión y lista
sin inventar códigos o reutilizar IDs públicos. Añadir, quitar, editar por CLI
y eliminar dispositivo mantienen ambos lados de la transacción de grupos y
la identidad estable; no se mezclan dispositivos por compartir MAC vacía.
CLI cuenta y muestra miembros sin MAC. habilita grupos editables también
sin MAC y Crear y añadir aplica efectivamente la pertenencia.


## Entrada de compañía independiente de espacios — 12/11/2026

Revisión solicitada sobre external.fiber-entry: el agrupador visual usa una
identidad externa independiente y no dibuja un recuadro de rack/CPD ni de
«sin rack». Ignora referencias de rack heredadas para representación y conserva
el puerto FIBER también al representar el contexto de la vista general. Los
bloques externos participan en el empuje de P139 sin convertirse en espacios
asignables. Si una posición guardada queda dentro de un área, se presenta fuera
de todas ellas; no se migra ni reescribe ubicación física de proyectos reales.
La validación compartida prohíbe rack, bandeja o CPD, incluido entorno exterior
de rack. El error existente conserva su origen y tiene texto ES/EN actualizado.
Símbolo circular con contorno discontinuo, trazos de fibra convergentes y puerto
central real; nombre e identificador debajo, sin imágenes raster nuevas.


## P140 — panel Raspberry Pi 1U, capacidad cinco — 12/11/2026


`.venv/bin/python -m pytest -q tests/test_raspberry_pi_panel.py
 tests/test_physical_placement.py tests/test_rack_skins.py
 tests/test_inventory_visibility.py --tb=short`: **34 passed, 5 skipped en 2.19 s**.
Capacidad cinco, rechazo atómico del sexto por API y base directa, idempotencia
del hijo ya alojado, movimiento, retirada/reutilización de plaza, guardar y
reabrir VLF, rechazo de 2U incluso sin rack, no anidación y bloqueo de borrado
poblado. Las bandejas normales siguen admitiendo seis o más equipos.
Los fallos iniciales fueron en el helper de prueba (argumento rack duplicado y
renombrado incompleto); se corrigió sin cambiar las validaciones del producto.


P140: también se rechaza convertir el panel a formato de sobremesa; el editor
fija rackmount y 1U, y ofrece únicamente frentes compatibles con el soporte.

### P140 — un RJ45 real por Raspberry Pi

Por indicación del usuario, el nuevo tipo `device.raspberry-pi` se crea con
un único RJ45 LAN1. Al alojar un registro genérico sin puertos, el adaptador
IDF lo completa dentro del mismo bloqueo/escritura; el Core exige exactamente
un RJ45 tanto a este tipo como a cualquier equipo del panel. No se puede borrar,
multiplicar o convertir a fibra su interfaz por una llamada directa. Los
puertos existentes de nombre distinto y sus cables se conservan; equipos
incompatibles se rechazan sin cambios. El alta dentro del panel queda limitada
al tipo Raspberry Pi. La skin dibuja el RJ45 de cada hijo desde sus datos reales;
no se crean puertos en el soporte.
