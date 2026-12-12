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
  [DATA-TASKS-AUDIT-2026-10-24.md](DATA-TASKS-AUDIT-2026-10-24.md).
- La evidencia local usa datos temporales, transportes simulados, fallos inyectados
  y barreras; no se ejecutan comandos en equipos ni se usan credenciales reales.
  Los 15 `confirmed=true` del JSON indican defectos presentes, no correcciones.
- La prioridad pasa a **REF-ACCESS-wol-permissions**, seguida de integridad de
  importaciones/workspaces y contexto/ciclo del monitor. No se alteran cierres
  anteriores ni se da por resuelto el bloqueo de firmas P40/P42.
- MIG-01 queda completada como evaluación documental inicial. MIG-02 a MIG-06
  quedan pendientes, con dependencias y riesgo en
  [LANGUAGE-MIGRATION-ASSESSMENT-2026-10-24.md](LANGUAGE-MIGRATION-ASSESSMENT-2026-10-24.md).
  No hay benchmarks de los candidatos ni decisión de retirar Python.

Suite integral local aislada: **1.690 aprobadas, 1 fallo, 1 omisión POSIX y
1.008 subpruebas aprobadas**, 396,71 s; incluye `legacy_gui` y navegador habilitado.
El único fallo fue `test_web_reference_artifact_is_current_and_self_contained`:
se incorporaron documentos sin regenerar todavía `reference/catalog.js`.
Se regenera el artefacto y se vuelve a verificar por separado: **las 2 pruebas de
`tests/test_web_reference.py` pasan** (0,86 s), incluido el caso que fallaba.
No se atribuye a producción ni se presenta como una integral limpia de una sola pasada.
No se midió cobertura nueva ni se ejecutó CI remoto.

Ruff, formato (529 archivos), Bandit al umbral de CI, pip check, catálogo de
1.623 puntos y referencia CLI pasaron durante la revisión. Referencia web,
higiene y `git diff --check` correctos al cierre. La configuración local conserva
el SHA-256 anterior. El diff confirma que no cambian fuentes, tests, GUI, packaging,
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
- Módulos/archivos: `core/settings_policy.py`, catálogo declarativo compartido,
  `apps/suite/settings.py`, adaptadores CLI/TUI de settings y filtro técnico del
  formulario `apps/ip/interfaces/gui/desktop.py`; pruebas de regresión y docs.
- Riesgo alto: bloquear por error opciones CLI históricas, perder preferencias
  ocultas o permitir escribir desde un adaptador con un ámbito falso. Las opciones
  explícitas `--tui-*`/`--close-gui-on-launch` conservan su finalidad administrativa
  local; el catálogo genérico y las llamadas remotas no reciben esa excepción.
- Impacto: listas de preferencias más limitadas; mismos formatos, firmas públicas,
  permisos, transacciones y proyecto compartido. El contexto lo fija el adaptador.
  Sin cambios en `gui/*`, estilos, composición visual, localStorage ni temas de
  GUI-DESIGN. Adaptadores GUI: solamente filtrado de campos con la política común.
- Verificación prevista: matriz GUI/TUI/CLI y launchers, guardado atómico y rechazo
  directo, compatibilidad CLI, proyecto compartido, autorización remota, conservación
  de valores ocultos; suite completa aislada, contratos, referencias y controles CI.

Implementación y efectos revisados:

- `core/settings_policy.py`: registro explícito por interfaz y dominio de launcher;
  una nueva clave del esquema no se convierte automáticamente en preferencia.
  `preference_visible` y `restriction` comparten la misma regla; el guardado sigue
  validando el lote completo y conserva los permisos administrativos del backend.
- `apps/suite/settings.py`: filtra programa y proyecto, incluidos objetos agregados
  de acceso remoto para no divulgar campos desconocidos futuros. Mantiene los valores
  ocultos, los snapshots de proyecto y las transacciones. La conversión de formulario
  comparte nombres canónicos y admite las columnas CLI/TUI separadas por comas.
- Adaptadores CLI/TUI: el catálogo y las consultas se limitan a preferencias propias
  y comunes; las opciones locales explícitas mantienen la administración compatible
  de TUI/GUI. Las llamadas remotas rechazan estas rutas y las administrativas incluso
  cuando el valor solicitado ya coincide: no pueden entrar en la transacción remota
  como un supuesto lote vacío. La consola integrada conserva su contexto CLI.
- `desktop.py` y la inicialización de su adaptador privado en `suite/gui.py`:
  contexto GUI/launcher fijado en servidor y filtrado de campos. No cambian firmas
  ni envoltorios RPC. Se excluye `cliCommandChaining`; solo el formulario de LANCTL
  ofrece `closeGuiOnLaunch`. Los recursos visuales y localStorage no se modifican.
- `apps/wire/tui/settings.py`: mantiene su archivo propio; valida claves, tipos,
  límites y columnas antes del guardado bajo lock, conservando anchuras no enviadas.
  No incorpora preferencias LANIP ni escribe la configuración general.
- `tests/test_interface_preferences.py` y ajustes de expectativas antiguas en
  `test_settings_policy.py`, `test_settings_catalog.py` y `test_suite_gui.py`: el catálogo ya no muestra
  IDs/rutas internos y el menú prueba la categoría por nombre, no por posición.
  El catálogo de esquema de bajo nivel y `set_program_value` conservan su API;
  el filtrado corresponde a los adaptadores de preferencias de usuario.

Resultado focalizado: **272 pruebas y 379 subpruebas correctas** (19,32 s).
Incluye los servicios de autorización anteriores y ambos TUI. La primera integral
registró 1.690 aprobadas y un fallo de expectativa en `test_suite_gui.py`: exigía
exponer todo el esquema en la GUI, incluidas rutas internas y opciones TUI. Se
sustituye por comprobaciones de preferencias GUI/comunes y rechazo de escritura
de campos ajenos, conservando la validación existente. Esa regresión pasa por
separado. No se cambia código de producción tras la primera integral; se vuelve
a congelar y ejecutar la suite completa con la expectativa corregida. Evidencia
del intento anterior: `.tool-reports/p69-interface-complete.log` y `.xml`.

**Resultado final local — P69 completada en fuentes:** **1.691 pruebas y 1.008
subpruebas aprobadas, una omisión POSIX en Windows, cero fallos**, en **463,94 s**.
Incluye las 56 regresiones nuevas, 360 subcasos de matriz, `legacy_gui` y navegador
Edge real. Cobertura combinada **72,4941 %**, líneas **75,9751 %**, ramas
**62,0901 %**; umbral del proyecto 60 %. El XML cuenta también las subpruebas
como casos: 2.700 entradas, de las cuales una corresponde a la omisión.

Las fuentes y pruebas permanecen idénticas al corte final congelado. **1.243 firmas
públicas previas idénticas**, dos funciones aditivas; ningún ID ni formato persistente
modificado. Opciones CLI, permisos y envoltorios RPC conservados. Los recursos
`gui/*` y el archivo real de configuración local permanecen idénticos por hash.
Ruff, formato (528 archivos), Bandit según CI, pip check/pip-audit, referencias,
catálogo de 1.623 puntos, higiene y `git diff --check` correctos.

Evidencia local: `.tool-reports/p69-interface-final.log`, `p69-interface-final.xml`,
`p69-interface-final.coverage`, `p69-interface-coverage.json`,
`p69-interface-contracts.json`, `p69-interface-final-frozen.json` y
`p69-interface-verification.json`. Se actualiza también el contrato de coordinación
`gui-auditor-sync.json`. Rama `codex/p69-interface-preferences`, versión
`0.3.4-alpha.1`, sin commit, publicación, instalación ni compilación nueva.

Dependencias: P71 puede reutilizar la política de preferencias junto con el ciclo
remoto ya resuelto; sus páginas siguen pendientes. Siguiente prioridad:
**REF-P34-migration** (adopción del runtime y estado global de plugins). Siguen
abiertos REF-P47-interface, REF-P50-session, P71/P72 y las certificaciones nativas
y CI remoto de estas fuentes. P40/P42 conservan el bloqueo externo por ausencia
de editor oficial y paquetes firmados autorizados. Este cierre no certifica una
versión estable ni sustituye el trabajo visual de GUI-DESIGN.

## REF-P69-remote-lifecycle: validación y plan — 22/10/2026

Objetivo: recuperar cambios incompletos del backend remoto y confirmar el
propietario/revisión que está escuchando antes de guardar preferencias.
Riesgo **Alto**: procesos, claves y dos ámbitos de almacenamiento. Dependencias
disponibles: política REF-P69-settings, bloqueo interproceso, escritura atómica,
identidad de procesos y supervisor AccessRuntime. Sin dependencia de GUI-DESIGN.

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

**Resultado final local — 22/10/2026:** 1.635 pruebas y 648 subpruebas correctas,
una omisión POSIX en Windows, cero fallos; **445,73 s**. Incluye `legacy_gui` y
navegador real (`LANCTL_GUI_BROWSER_TESTS=1`). Cobertura combinada con ramas
**72,3180 %**; sentencias **75,8396 %** y ramas **61,7641 %**, umbral del proyecto
60 %. Fuentes congeladas durante esta ejecución, datos aislados y configuración
local del usuario idéntica por hash antes/después.

Ruff, formato completo (527 archivos), Bandit con el umbral de CI, pip check,
pip-audit (sin vulnerabilidades conocidas), catálogo de **1.619 puntos**,
referencias CLI/web, higiene y `git diff --check` correctos. Se contrastaron los
controles con el workflow local de GitHub; no se ha ejecutado CI remoto de estas
fuentes. Las **1.241 firmas públicas anteriores son idénticas**; dos funciones
aditivas de ciclo de vida. Sin cambios en JS/CSS/HTML, IDs públicos ni opciones CLI.

Artefactos locales: `.tool-reports/p69-remote-complete.log`,
`p69-remote-complete.xml`, `p69-remote-complete.coverage`,
`p69-remote-coverage.json`, `p69-remote-contracts.json` y
`p69-remote-verification.json`. **REF-P69-remote-lifecycle y REF-P69-settings
completadas en fuentes.** Siguiente tarea recomendada: P69, preferencias por
interfaz/launcher, respetando la coordinación con GUI-DESIGN.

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

- Transacción de aplicación alrededor del guardado final CLI y del servicio
  común GUI/TUI. El registro privado v1 guarda intención antes de cada escritura,
  distingue persistencia confirmada de fallo previo y permite reintentar tras
  una interrupción. La comparación del área de acceso conserva también cambios
  posteriores ajenos, como el proyecto seleccionado. Una revisión ajena bloquea
  la reparación en lugar de sobrescribirla.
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

Objetivo: validar y autorizar el lote completo antes de guardar preferencias,
sin depender del parser CLI desde GUI/TUI. Riesgo **Alto** por almacenamiento
compartido, administración remota y compatibilidad de adaptadores.
Dependencias disponibles: configuración v2, bloqueo interproceso, contexto de
proyecto y validadores de dominio. No requiere cambios visuales GUI-DESIGN.

Archivos previstos: `core/settings_catalog.py`, nueva política compartida,
servicio de aplicación en `apps/suite`, adaptador remoto en `apps/access`,
`commands/settings.py`, `settings_menu.py`, GUI suite/desktop y editor TUI.
Conservar firmas RPC/CLI, IDs públicos y formato persistente. Las rutas
internas se conservan en almacenamiento y opciones CLI locales explícitas;
el catálogo de preferencias no concede administración por categoría.

Orden: política y validación del lote; preautorización remota; adaptadores
GUI/TUI/CLI; regresiones y suite integral; catálogo/referencias y backlog.
Verificar valores no finitos, tipos, claves internas, ámbito/launcher, llamadas
directas, CLI integrado, permisos remotos, fallos previos al guardado y proyecto
compartido. Se mantiene separada la certificación nativa y CI publicada.

Hallazgo estructural adicional: el backend remoto inicializa varios archivos,
genera claves y arranca/detiene procesos. Una excepción posterior no equivale
a una transacción reversible. Registrar **REF-P69-remote-lifecycle** antes de
ampliar ese ciclo: preparación sin efectos, compensación y confirmación del
proceso propietario (riesgo Alto). Esta corrección garantiza rechazo de
validación/autorización antes de escribir y elimina el éxito falso tras una
denegación; no certifica recuperación transaccional ante caída del proceso.

### Implementación y comprobación de REF-P69-settings

**Resultado final local — 22/10/2026:** 1.592 pruebas y 648 subpruebas correctas,
una omisión POSIX en Windows, cero errores/fallos, 443,38 s. Incluye
`legacy_gui` y navegador real (`LANCTL_GUI_BROWSER_TESTS=1`). Cobertura combinada
con ramas **72,1686 %**; sentencias 75,7235 %, ramas 61,4837 %; umbral 60 %.
Ruff y formato completos, Bandit con el umbral de CI, pip check, pip-audit
(sin vulnerabilidades conocidas), catálogo **1.578 puntos**, referencias CLI/web,
higiene y `git diff --check` correctos. No se alteraron fuentes durante esta
última ejecución, ni la configuración local restaurada (`workers=64`).

Artefactos locales: `.tool-reports/p69-complete.log`, `p69-complete.xml`,
`p69-complete.coverage`, `p69-coverage.json`, `p69-contracts.json` y
`p69-verification.json`. La primera integral terminada registró cuatro fallos
(una expectativa del parser TUI y tres pruebas dependientes del entorno);
las 56 pruebas relacionadas pasan tras corregir sus fixtures y expectativas.
La repetición completa anterior es la evidencia final, no ese primer intento.


- Servicio `apps/suite/settings.py` con contexto de interfaz/launcher/ámbito
  construido por cada adaptador. Política en `core/settings_policy.py` y
  validadores compartidos; las denegaciones se aplican también al guardar.
- GUI/TUI dejan de construir el parser para guardar. Las opciones y firmas
  CLI continúan; las rutas administrativas clásicas quedan en CLI local.
  El catálogo local conserva metadatos de solo lectura para compatibilidad;
  el remoto excluye rutas internas. La separación completa de preferencias
  entre interfaces sigue perteneciendo a P69.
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

Pruebas enfocadas finales: **258 correctas, 19 subpruebas y una omisión POSIX**,
incluidas **47 regresiones nuevas**. La suite integral se ejecutó sobre fuentes congeladas.
Contratos: **1.226 firmas públicas anteriores idénticas**, ninguna retirada;
15 adiciones. Sin modificación de JS/CSS/HTML ni de la versión `0.3.4-alpha.1`.
La restricción del catálogo genérico es deliberada: rutas internas se gestionan
por los comandos locales existentes, no por un editor de preferencias.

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

Objetivo: conectar cierre, temporizador y selección compartida a las consolas
LANWIRE/LANRACK. Dependencias satisfechas: REF-P84-save-modes y P88;
el límite de mutación ya fija el proyecto y guarda después de liberar locks.
Riesgo **Alto**: una selección concurrente puede desviar una edición o un
guardado. Las rutas explícitas deben permanecer fijas aunque coincidan con
el proyecto inicial. No se modifica el ciclo de vida GUI.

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

Regresiones nuevas: **48 casos** en `tests/test_physical_console_session.py`;
VLF reales y temporizadores reales más comprobaciones deterministas de plazos.
Incluyen los seis modos, cambio concurrente durante edición/confirmación,
bases explícitas y externas, cancelación, disco lleno, EOF, errores de
configuración, limpieza y rutas GUI independientes. Verificación relacionada
anterior a los dos últimos casos: 183 correctas y una omisión de navegador;
la suite integral se ejecuta con navegador habilitado.

Contratos: 1.220 firmas anteriores cotejadas, 1.219 idénticas y una ampliación
compatible (`command_console`: `on_close=None`, `notifications=None`, solo por
nombre). Seis adiciones; ninguna retirada ni incompatibilidad. Los parsers,
IDs públicos, permisos, API de plugins y recursos `gui/*` permanecen iguales.
Catálogo: 1.560 puntos. Referencias CLI/web verificadas; Ruff y formato (519
archivos), Bandit, `pip check`, compilación e higiene correctos.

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
$env:LANCTL_GUI_BROWSER_TESTS='1'
$env:COVERAGE_FILE='.tool-reports/p84-session-complete.coverage'
.venv/Scripts/python.exe -m coverage run --branch --source=src -m pytest -p no:cacheprovider -m 'legacy_gui or not legacy_gui' --junitxml=.tool-reports/p84-session-complete.xml -v *> .tool-reports/p84-session-complete.log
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

Objetivo: aplicar el disparador `change` a las ediciones físicas confirmadas
de CLI/TUI y reutilizar el mismo límite de operación en los servicios GUI.
Dependencias satisfechas: inventario físico por proyecto/VLF (REF-P84), política
central de guardado y contexto de operación que fija el proyecto durante una
mutación. Riesgo **Alto** por locks, errores posteriores al commit y selección
compartida. Los permisos, parsers y firmas públicas anteriores se conservan.

Archivos previstos: nuevo límite en `core/projects/physical_mutations.py`,
notificación de escrituras de `core/session.py`, procesador y TUI LANWIRE,
servicios `wire/gui_service.py` y `rack/service.py`, adaptación no visual de
`suite/launcher_gui.py`, importación física y regresiones. No guardar dentro
de `update_json`: marcar escrituras en el contexto local y vaciarlo una vez
terminada la operación exterior, con sus locks ya liberados. Las lecturas y
operaciones rechazadas sin escrituras no deben guardar ni exportar otra base.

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
- `apps/wire/gui_service.py`, `apps/rack/service.py` y el adaptador no visual
  `apps/suite/launcher_gui.py`: sustituyen el guardado específico del RPC por
  el mismo límite de los servicios. CPD de LANWIRE conserva explícitamente su
  ruta de mutación. No se alteran recursos `gui/*` ni contratos RPC/permisos.
- `core/projects/physical.py`: la importación explícita utiliza la política
  del proyecto elegido y conserva el archivo de origen.
- Un fallo de VLF conserva el origen real en
  `LANCTL.Project.Physical.Autosave`, registra que la base ya fue modificada y
  pide reintentar el guardado. Si además falló la operación, su excepción
  original no se sustituye por el error del guardado.

Regresiones en `tests/test_physical_save_modes.py`: 32 casos nuevos. Incluyen
los seis modos, una política de plugin, CLI real, acciones TUI, CPD/GUI,
lecturas sin escritura, bases externas, importación, fallo de disco, lotes
parciales, cambio de selección antes del commit y dos comandos concurrentes.
La toma de todos los locks desde otro hilo durante el guardado comprueba que
el editor ya los ha liberado. La selección posterior a un commit pendiente
es rechazada correctamente por la protección existente; la prueba de cambio
concurrente sitúa la selección antes del commit, sin desactivar esa protección.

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
- Los recursos `gui/*` conservan sus hashes iniciales. El cambio del adaptador
  `launcher_gui.py` reutiliza la política común sin modificar controles visuales
  ni firmas RPC. No se compilaron, instalaron o publicaron distribuciones.

Comando integral reproducible (PowerShell):

```powershell
$env:LANCTL_GUI_BROWSER_TESTS='1'
$env:COVERAGE_FILE='.tool-reports/p84-save-complete.coverage'
.venv/Scripts/python.exe -m coverage run --branch --source=src -m pytest -p no:cacheprovider -m 'legacy_gui or not legacy_gui' --junitxml=.tool-reports/p84-save-complete.xml -v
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

Archivos previstos: protocolo y adaptador de proceso nuevos en `core/plugins`,
`isolated_runtime.py`, `authorization.py`, `manager.py`, `models.py`, pruebas
de runtime/revocación y documentación de plugins. Riesgo **Crítico** por
concurrencia y permisos. Se mantiene la API pública anterior y el protocolo
aislado v1; el v2 tiene un catálogo de operaciones acotado y documentado.
Verificar revocación durante llamadas, procesos/hilos que no cooperan,
dependencias, cambio de generación, firma/confianza, límites y mensajes
inválidos, además de toda la suite. No modificar GUI-DESIGN ni publicar builds.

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

Fuentes finales de `codex/ref-p34-runtime`, versión `0.3.4-alpha.1`, conservando
los cambios locales anteriores. No se modificaron las vistas de GUI-DESIGN.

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
$env:LANCTL_GUI_BROWSER_TESTS='1'
$env:COVERAGE_FILE='.tool-reports/p34-verified.coverage'
.venv/Scripts/python.exe -m coverage run --branch --source=src -m pytest -p no:cacheprovider -m 'legacy_gui or not legacy_gui' --junitxml=.tool-reports/p34-verified.xml -v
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

Fuentes de `experimental-gui`, versión `0.3.4-alpha.1`, incluidos los cambios
locales de este ciclo. La ejecución completa final incorpora pruebas heredadas
y navegador real de Edge sin interfaz visible (`LANCTL_GUI_BROWSER_TESTS=1`):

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

Evidencia local ignorada por Git: `.tool-reports/backlog-20261021-complete.log`,
su JUnit `.xml`, `backlog-20261021-complete-coverage.json` y
`backlog-20261021-contracts.json`. La suite se ejecutó con Coverage, `--branch`,
`--source=src`, `-p no:cacheprovider` y `-m 'legacy_gui or not legacy_gui'`.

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
| P02 | Verificado: detección de cambios, escritura atómica, bloqueo, error de disco, recarga y conservación semántica del inventario. | `test_project_save_policy.py`, `test_file_transaction.py`, `gui_native_smoke.py` |
| P03 | Verificado: guardado activo/sin proyecto, atajo reasignado en gestores y con escaneo activo; los formularios guardan sus propios datos. Los modales de acceso/cierre conservan sus acciones locales. | `test_backlog_projects.py`, `test_tui.py` |
| P04 | Verificado: descubrimiento, paquetes, dependencias, permisos, activación, revocación y error; esquema de configuración inválido no oculta todos los plugins. | `test_plugins.py`, `test_backlog_plugins.py`, `test_suite_gui.py` |
| P05 | Corregido el flujo GUI de confianza: distingue falta de firma y falta de autorización del editor. Un LCP firmado coincidente puede autorizarse; cancelar, otra versión o paquete sin firma no concede confianza. | `test_backlog_plugins.py`, `test_suite_browser.py` |
| P06 | Corregido: Configurar depende de campos disponibles, incluidos valores por defecto sin archivo guardado; se recalcula al cargar el catálogo. | `test_backlog_plugins.py`, `test_suite_browser.py` |
| P07 | Verificado: guardado manual del proyecto activo. Editar otro proyecto modifica sus metadatos directamente, sin copiarle el inventario activo. | `test_tui.py`, `test_project_save_policy.py`, `gui_native_smoke.py` |
| P08 | Implementados los siete campos: nombre, descripción, autor, LAN, ubicación, empresa y responsable. Se mantienen UUID, inventario y hashes válidos. | `test_backlog_projects.py`, `test_settings_catalog.py` |
| P09 | Formularios TUI/GUI de creación y edición; vista compacta y desplazamiento hasta el campo seleccionado. | `test_tui.py`, `test_backlog_projects.py`, `test_suite_browser.py` |
| P10 | Validación antes de escribir; cancelación de cambios requiere confirmación. Una revisión obsoleta o un fallo de disco conserva el VLF anterior. | `test_backlog_projects.py`, `test_suite_browser.py` |
| P11 | Catálogo e información se recargan tras operaciones; la edición de un proyecto no activo notifica al proyecto correcto sin cambiar las sesiones. | `test_project_catalog.py`, `test_backlog_projects.py`, `test_tui.py` |
| P12 | Preferencia persistente CLI/TUI/GUI sin argumentos y prioridad de argumentos explícitos. Probada selección en código y ejecutables; GUI nativa sin argumentos. CLI/TUI empaquetados probados con entrada redirigida, no con clic manual en Explorer. | `test_backlog_startup.py`, `gui_coordination_smoke.py`, `portable_smoke.py` |
| P13 | Cierre opcional de LANCTL solo tras confirmar disponibilidad del launcher. Fallo conserva ventana; prueba nativa confirma que el hijo sobrevive al padre. | `test_backlog_startup.py`, `gui_coordination_smoke.py` |
| P14 | Exclusión real entre procesos, recuperación después de terminar el propietario, restauración y primer plano en Windows. Aperturas simultáneas del ejecutable portable dejan una sola GUI. | `test_backlog_startup.py`, `gui_coordination_smoke.py`, `portable_smoke.py` |
| P15 | LANCTL/LANIP simultáneos, feedback de apertura/cierre, eventos dirigidos al proyecto correcto y aislamiento entre proyectos. Las demás aplicaciones tienen coordinación CLI/TUI, no una GUI nueva. | `test_coordination.py`, `test_backlog_projects.py`, ambos smokes de coordinación/portable |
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
| P30 | No se solapan escaneos; cancelación, recuperación tras fallo, cierre de CLI integrado y liberación del bloqueo GUI después de una caída. | `test_tui.py`, `test_suite_gui.py`, `test_backlog_startup.py`, smokes nativos |
| P31 | Catálogo regenerado, orígenes conservados, contratos de eventos/funciones sin renombrar y comunicación por proyecto. | `test_error_catalog.py`, `test_errors.py`, `test_plugins.py`, `test_coordination.py` |
| P32 | **Parcial**: Windows desde fuentes y seis ejecutables portable comprobados. Pendientes Windows instalado limpio, Linux ARM64 y sesión SSH real desde otro equipo. | Comandos abajo; `.github/workflows/release.yml` contiene la matriz de distribución |
| P33 | Hallazgos, reproducción, gravedad, correcciones y límites registrados en este documento. | Tabla siguiente |

## Hallazgos corregidos

| Gravedad | Reproducción / problema | Impacto y aceptación |
| --- | --- | --- |
| Alta | Editar metadatos desde dos ventanas y guardar la antigua después. | Evita pérdida silenciosa: revisión optimista rechaza el segundo guardado y conserva inventario/UUID. |
| Alta | Abrir simultáneamente dos GUI del mismo launcher. | Evita duplicados y estados divergentes: bloqueo de vida del proceso, foco de instancia existente y recuperación tras caída. |
| Media | Ctrl+S en SETTINGS o en formulario de proyecto; terminal POSIX con IXON. | Antes no confirmaba el formulario o podía pausar la salida. Guarda el destino local y conserva/restaura los atributos TTY. |
| Media | Seleccionar y editar proyecto B desde una sesión cuyo activo es A. | Los observadores de B no recibían el aviso. Ahora se publica sobre B y A conserva su contexto. |
| Media | Activar WOL sin firma marcando todos los permisos. | La GUI explicaba el fallo demasiado tarde y remitía solo al CLI. Distingue firma/confianza y ofrece autorización verificable de un LCP firmado. |
| Media | Cancelar/cerrar un formulario GUI/TUI con cambios. | Evita perder la edición sin una decisión explícita. |
| Media | Cambiar continuamente de comandos con salidas grandes. | Retención acotada de historial y salida; conserva las entradas más recientes. |
| Baja | Plugin sin campos que ofrece Configurar. | Elimina paneles vacíos sin ocultar ajustes predeterminados disponibles. |
| Baja | Redimensionar un formulario largo o mostrar categorías con texto mal codificado. | Campo seleccionado visible, filas ajustadas al ancho y etiquetas corregidas. |

## Contratos y alcance

- Se conservan IDs públicos de cuatro segmentos, contratos de eventos y funciones,
  formatos VLF/LCP y rutas de importación. No se mueve ni renombra un contrato.
- `startup` es una ampliación aditiva del esquema de configuración. Los archivos
  previos mantienen CLI y ventana principal abierta. Se conservan aliases planos
  para consumidores existentes.
- `DesktopApi.create_project` conserva sus argumentos anteriores; los metadatos
  son un argumento opcional. La edición usa un servicio común para TUI/GUI.
- La cola de coordinación mantiene versión 1, propietarios y acciones permitidas;
  `view gui` se admite también para la GUI raíz. No se habilita ejecución de shell.
- La validación de editores, firmas y permisos no se relaja. Para activar el WOL
  distribuido sin firma aún hace falta publicar/obtener un LCP firmado por su editor.

## Ejecución reproducible

Resultado de la suite completa, incluidas GUI legacy y pruebas de navegador:
**964 pruebas y 643 subpruebas aprobadas; 1 prueba POSIX omitida en Windows**.
Cobertura combinada de líneas/ramas: **67,55 %**, superior al mínimo del 60 %.
Ruff, formato, Bandit (perfil de release), catálogos, referencias, higiene y
comprobación de espacios de Git pasan. Los smokes nativos de Windows también
confirman restauración/primer plano y supervivencia del launcher al cerrar LANCTL.

En Windows, desde el entorno `.venv` del proyecto:

```powershell
$env:LANCTL_GUI_BROWSER_TESTS='1'
python -m coverage run --branch --source=src -m pytest -m 'legacy_gui or not legacy_gui' -q
python -m coverage report --precision=2 --fail-under=60
python tests/gui_native_smoke.py
python tests/gui_coordination_smoke.py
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

1. Windows limpio: instalar, actualizar y desinstalar Setup; repetir el arranque
   con doble clic en Explorer y terminal interactiva para CLI/TUI/GUI. No se
   altera la instalación del usuario para simular una máquina de pruebas.
2. Linux ARM64: suite completa, prueba POSIX omitida aquí, paquete y terminal
   real. Este equipo no tiene una distribución WSL instalada ni un runner ARM64.
3. Acceso remoto: sesión SSH real, persistencia/cancelación y desconexión desde
   otro equipo autorizado; aquí solo se verifican sus regresiones locales.
4. Distribución de WOL: obtener/publicar el LCP firmado y su huella de editor;
   el arreglo de interfaz no convierte el paquete sin firma en uno autorizado.

## Revisión de backend de plugins — 16/10/2026 (P34, P40/P42)

Alcance de AUDITOR: `core/plugins/manager.py`, `package.py`, `publishers.py`,
regresiones nuevas en `tests/test_plugin_security_review.py` y documentación.
GUI-DESIGN conserva las ventanas, formularios, diálogos, estilos y empaquetado.
Las correcciones se realizan en la rama de trabajo existente, sin modificar
los paquetes instalados ni conceder permisos o confianza en los datos del usuario.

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

Suite completa final, incluidas GUI legacy y pruebas de navegador:
**1.013 pruebas y 643 subpruebas aprobadas; 1 prueba POSIX omitida en Windows**,
en 113,72 segundos. Cobertura combinada: **67,83 %**, por encima del mínimo
del 60 %. Las fuentes comprobadas no cambiaron durante la ejecución.
Los resultados del 15/10/2026 de la sección anterior son históricos.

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

El formato global aún señala cinco archivos del trabajo paralelo de GUI-DESIGN:
`src/lanctl/apps/ip/interfaces/gui/desktop.py`, `src/lanctl/apps/suite/gui.py`,
`src/lanctl/core/session.py`, `tests/test_distribution.py` y
`tests/test_suite_browser.py`. AUDITOR no los modifica para evitar solaparse.
Queda pendiente ese ajuste antes de integrar. Los binarios/instaladores generados
en paralelo tampoco se consideran certificados por estas pruebas de fuentes;
deberán incorporar las correcciones finales del backend y validarse después.

## GUI: comprobación local del 16/10/2026

- P36/P41: `test_project_defaults_do_not_require_a_folder_picker` y navegador
  comprueban carpeta predeterminada editable y LAN inicial sin selector obligatorio.
- P37/P39: `test_home_terminal_and_project_defaults_fit_client_area` comprueba
  Inicio sin scroll y salida de terminal desplazable con entrada visible a
  790×570, 660×460 y 1440×900.
- P38: `test_complete_settings_catalog_and_edit_use_shared_validation` compara
  el catálogo completo y comprueba guardado y rechazo de un valor inválido.
- Confirmaciones: `test_project_edit_form_discard_confirmation_and_preserved_revision`
  comprueba el diálogo de aplicación y la conservación de cambios al cancelar.
- Plugins GUI: `test_signed_plugin_replacement_checks_identity_and_signature`
  verifica ID/firma antes de instalar y que no se concede confianza implícita.
- Smoke nativo local: LANCTL verifica catálogo, valores iniciales, icono HICON
  y cierre; LANIP verifica crear/editar/grupos/guardar/cambiar/restaurar/cerrar.
- Pasada completa local: 961 pruebas, 643 subtests; seis omitidas y 21 excluidas.
  Las pruebas de navegador se ejecutaron por separado con su opción habilitada.

Estas verificaciones no certifican Linux ni una instalación limpia de Windows.
La auditoría de distribución de firmas de plugins se mantiene en AUDITOR.

## P43: carga de iconos en Windows — 16/10/2026

Causa reproducida: `run_gui()` de LANCTL y LANIP entregaba respectivamente
`lanctl.png` y `lanip.png` a `webview.start`. El backend WinForms de pywebview
invoca `System.Drawing.Icon` sin convertir la imagen. Ambos PNG generan la
misma `ArgumentException` de la traza original; los ICO incluidos cargan como
iconos nativos de 32×32. La selección del recurso queda centralizada en
`apps/suite/window_style.py`: ICO en Windows, PNG en las otras plataformas.
No se modifica la dependencia instalada ni se oculta la excepción con un
manejador genérico. No cambian imágenes, estilos, parsers ni contratos del Core.

`tests/test_gui_window_icons.py` ejecuta los dos puntos de entrada con WebView
simulado, comprueba plataforma y contenido del recurso, y repite con una ruta
de extracción PyInstaller con espacios. Cuatro casos adicionales usan el
constructor real de .NET en Windows y liberan sus recursos. Resultado antes
de corregir: ocho fallos y ocho aprobados; después: **16 aprobados**. Con las
pruebas relacionadas de GUI y distribución: **69 aprobados**.

GUI-DESIGN comenzó otros cambios durante esta revisión. Para verificar P43 sin
incorporar trabajo incompleto, se exportó `a6fadc8e88cd0ac3fcd41e882cec57ff74c489b2`
y se aplicaron únicamente los tres módulos de la corrección y su nueva prueba.
Sobre esa copia se ejecutó la suite completa, incluidas GUI legacy y navegador:
**1.029 pruebas y 643 subpruebas aprobadas, una omisión POSIX, 90,94 segundos**.
Comparación AST: conservadas las **101 firmas de funciones y métodos existentes**
de esos tres módulos. Ruff, catálogo de errores (1.237 puntos) y referencias
CLI/web de esa copia pasan. El árbol compartido no se considera certificado
por este resultado: una ejecución anterior coincidió con cambios de GUI-DESIGN
y falló en tres pruebas de sus parsers, distribución y apertura de launchers.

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

Comprobación final del adaptador especializado añadido durante el trabajo de
GUI-DESIGN: `suite/launcher_gui.py` repetía el PNG incompatible. Se modificaron
solo la importación del selector y el argumento `icon` de `webview.start`.
Ocho casos nuevos invocan ese punto de entrada con LANWIRE, LANRACK, LANACCESS
y LANMON y cargan el recurso resultante con .NET, desde fuentes y rutas de
extracción. Los ocho reproducen la excepción antes del ajuste y pasan después:
**24 regresiones P43 aprobadas** en el árbol compartido. Esta comprobación no
certifica las nuevas interfaces completas de GUI-DESIGN ni las incorpora al
instalador aislado descrito arriba. La última prueba de los ejecutables aislados
también verifica el cierre normal de LANCTL y LANIP una vez termina su bootstrap.

## Integración de la plantilla de plugins — P44, 16/10/2026

GUI-DESIGN cambió únicamente el documento inicial de `data_migration.py` a
`{"schemaVersion": 1, "plugins": {}}`. AUDITOR verificó el cambio en una carpeta
temporal independiente: `ensure_data_layout()` genera exactamente ese esquema
y el constructor real de `PluginManager` completa el descubrimiento sin el
error del registro. No se cambian el gestor ni sus comprobaciones de permisos,
firmas o confianza de editores durante esta integración.

También se comprobó el caso previo: con `registry.json` igual a `{}`, repetir
`ensure_data_layout()` conserva el archivo y el gestor sigue rechazándolo.
P44 permanece parcial hasta resolver explícitamente esa compatibilidad y
verificar el recorrido de arranque correspondiente. La compilación aislada
`dist/p43-verified` se generó antes del ajuste de la plantilla y no lo contiene.

Validación relacionada: **50 pruebas y 17 subpruebas aprobadas** al ejecutar
`tests/test_data_migration.py` y `tests/test_plugin_security_review.py`.

## Launchers con GUI real: verificación del 16/10/2026

- Suite completa: **1022 pruebas superadas**, 643 subtests; seis omitidas y 21
  excluidas. Navegador: seis pruebas adicionales con la opción habilitada.
- `tests/test_launcher_gui.py`: persistencia IDF, conexiones incompatibles y
  ocupadas, revisión frente a ediciones antiguas, renombrado de puertos y
  actualización de referencias; visor LANRACK; cifrado portable y enlace de
  credenciales; métricas reales guardadas; contexto de proceso; modos directos
  y enrutados; registro inicial de plugins con esquema válido.
- `tests/launcher_gui_native_smoke.py`: cuatro ventanas nativas, API real,
  operaciones con datos temporales, contexto y cierre.
- `tests/launcher_suite_native_smoke.py`: los cuatro botones de LANCTL abren
  simultáneamente sus aplicaciones, reciben IPC y cierran sin dejar sesiones.
- Los cuatro ejecutables compilados se han abierto con `--gui` en este Windows;
  se han comprobado sus recursos frente a las fuentes, iconos HICON, IPC,
  reconocimiento de `--gui` y cierre con código cero.
- Instalador local reconstruido en `dist/gui-current`, incluyendo accesos de
  menú a las seis GUI. No se ha publicado una versión ni ejecutado la matriz de
  instalación limpia/Linux/acceso remoto de P32.

## LANWIRE GUI: lista y topología interactivas (16/10/2026)

- Vistas independientes a pantalla completa; detalle por pestañas con JSON
  copiable, edición validada, grupos del TUI y clasificación cable/Wi-Fi/mixta.
- Lienzo con zoom, desplazamiento, posiciones manuales, distribución por
  componentes, enfoque por niveles, minimapa, navegación y enlaces por puerto.
- Filtros combinables, columnas configurables y redimensionables, selector de
  proyecto VLF y configuración agrupada con etiquetas legibles.
- Almacén físico compartido explícito; fallo de apertura de proyecto conserva
  el contexto. Las revisiones evitan sobrescribir ediciones concurrentes.
- Validación: suite general 1.027 passed, 8 skipped, 21 deselected; prueba de
  navegador contra WireGuiService real (edición, filtros, puertos, desconexión,
  JSON, doble clic y navegación); regresiones visuales de los otros launchers;
  arranque/puente/cierre nativo de LANWIRE en Windows. Los datos usados son
  temporales, sin modificar proyectos ni inventario del usuario.

## P44: migración del registro vacío histórico — 16/10/2026

### Validación y planificación previas

Se revisaron las reglas del proyecto, el estado del árbol compartido y todas
las tareas abiertas. El plan de objetivos, módulos/archivos, dependencias,
conflictos, riesgos e impacto está en «Orden de ejecución validado» del backlog.
P44 se adelantó por bloquear el arranque con datos antiguos; P40/P42 conservan
un seguimiento único. Los cambios visuales siguen asignados a GUI-DESIGN.

La plantilla de datos nuevos ya estaba corregida por GUI-DESIGN. El problema
restante era `{}` persistido por versiones anteriores. `ensure_data_layout()`
se invoca desde LANIP, mientras otras entradas acceden directamente al gestor:
corregir solo ese inicializador no cubría todos los consumidores. Se eligió el
lector compartido y se reutilizó el lock reentrante y la escritura atómica
existentes. Riesgo estimado de la intervención: **Alto**, por afectar al registro
de autorizaciones. No se requirieron dependencias nuevas ni una refactorización
estructural adicional durante la implementación.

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

`data_migration.py` se verificó sin volver a modificarlo. Los cambios previos de
GUI-DESIGN y los de P43 se conservaron; no se añadieron funcionalidades de GUI.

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
- Suite completa con navegador y GUI legacy: **1.073 pruebas y 643 subpruebas
  aprobadas; una prueba POSIX omitida en Windows**, en 130,95 segundos. Cobertura
  de ramas combinada: **68,0842 %**, superior al umbral del 60 %.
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
$env:LANCTL_GUI_BROWSER_TESTS='1'
$env:COVERAGE_FILE='.tool-reports/p44/.coverage'
python -m coverage run --branch --source=src -m pytest -m 'legacy_gui or not legacy_gui' -q --tb=short --junitxml .tool-reports/p44/full-suite.xml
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

El formato global sigue pendiente en seis archivos de cambios anteriores:
`src/lanctl/apps/access/manager_cli.py`, `src/lanctl/bootstrap/lanmon.py`,
`src/lanctl/core/data_migration.py`, `tests/launcher_gui_native_smoke.py`,
`tests/test_suite_browser.py` y `tests/test_suite_gui.py`. Debe corregirse antes
de integrar; no se alteraron esos archivos al resolver P44.

Los instaladores ya existentes no incorporan esta migración; quedan su
reconstrucción y las comprobaciones externas de P32. Tampoco se cierra P40/P42:
la distribución de LCP oficiales firmados requiere la identidad y los paquetes
autorizados del editor. El resto de pendientes conserva su orden y responsable
en el backlog. No se cambió la versión del programa ni se publicó una entrega.

## LANWIRE P55–P63 y CPD LANRACK P64–P65 — 17/10/2026

Implementadas las correcciones en fuentes manteniendo grafito y lima. LANWIRE
separa Interior de racks y Vista general, con contenedores por rack/CPD, filtros,
contexto de extremos externos y agrupación desplegable de enlaces paralelos.
La distribución determinista usa fuerzas de conexiones y separación de tarjetas;
solo los conjuntos sin enlaces se ordenan en cuadrícula. También considera los
enlaces salientes al organizar los equipos dentro de cada rack. Los puertos se
distribuyen por medio, ocupación y posición del destino, conservando sus nombres.
Los cables usan coordenadas DOM de sus puertos, etiquetas con fondo y guías,
abrevian con poco zoom y permiten consultar nombre, medio y extremos completos.
Pulsar un puerto del lienzo selecciona el equipo; conectar sigue siendo una acción
explícita de su ventana de datos. El doble clic desde Lista conserva el acceso
para centrarlo en Topología.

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

Entrega final verificada: los seis ejecutables contienen el servicio CPD, los
recursos gráficos idénticos a las fuentes finales y la versión 0.3.4-alpha.1.
LANWIRE, LANRACK, LANACCESS y LANMON compilados abren y cierran correctamente,
con ventana, icono, coordinación IPC y recursos válidos. El instalador local
`dist/gui-current/LANCTL-0.3.4-alpha.1-gui-setup.exe` se generó correctamente
(135.025.921 bytes). Evidencia: `tmp/cpd-frozen-resources.log`,
`tmp/cpd-frozen-windows.log`, `tmp/cpd-build-delivery.log` y
`tmp/cpd-installer-final.log`. No se instaló ni publicó automáticamente.
P55–P65 quedan completadas para esta entrega; las certificaciones externas de
P32 y las tareas de plugins ajenas a este cambio mantienen su estado propio.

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

Fuentes principales: `apps/rack/skins.py`, `rack/service.py`,
`suite/launcher_gui.py`, validación de ubicación en `wire/gui_service.py`,
`gui/rack-skins.js`, `gui/physical-gui.js`, HTML/CSS compartidos y
`tests/test_rack_skins.py`. No se modifican proyectos ni inventarios del usuario.
Evidencia local: `tmp/rack-skins-full.log`, `tmp/rack-skins-final-browser.log`,
`tmp/rack-skins-targeted.log`, `tmp/lanrack-skins.png` y logs de empaquetado.

Empaquetado final de P66: los seis ejecutables tienen versión 0.3.4-alpha.1,
servicio de skins incluido y recursos HTML/CSS/JS idénticos a las fuentes.
LANWIRE, LANRACK, LANACCESS y LANMON compilados abren y cierran correctamente
con ventana, icono e IPC. El instalador actualizado
`dist/gui-current/LANCTL-0.3.4-alpha.1-gui-setup.exe` se generó con éxito
(135.076.670 bytes), sin instalarlo ni publicarlo automáticamente. Evidencia:
`tmp/rack-skins-frozen-resources.log`, `tmp/rack-skins-frozen-windows.log`,
`tmp/rack-skins-build.log`, `tmp/rack-skins-root-ip.log` y
`tmp/rack-skins-installer.log`.

### Aclaración P66: puertos decorativos — 17/10/2026

Los puertos de las skins quedan explícitamente sin eventos de puntero, foco ni
acciones propias. No abren conexiones ni muestran respuestas individuales al
pasar el ratón. El acceso a los datos se conserva en la unidad completa del rack.
Las tres regresiones existentes de skins pasan con el cambio; no se añaden
pruebas que solo dupliquen las reglas CSS. No hay cambios de datos ni de contratos.
Las futuras ampliaciones mencionadas por el usuario quedan por concretar.

El ajuste decorativo queda también incluido en los seis ejecutables y en el
instalador local actualizado. Recursos finales comprobados contra las fuentes,
versión 0.3.4-alpha.1 y compilación del Setup correctas. Evidencia:
`tmp/rack-skins-passive-build.log`, `tmp/rack-skins-passive-resources.log` y
`tmp/rack-skins-passive-installer.log`. No se instaló automáticamente.

## Servicios, datos e instalación — AUDITOR, 17/10/2026

Se validaron dependencias antes de implementar y se comunicaron firmas y
payloads mediante `.tool-reports/gui-auditor-sync.json`. GUI-DESIGN conserva
los adaptadores y recursos visuales. AUDITOR no cambió rama ni versión
(`experimental-gui`, `0.3.4-alpha.1`), no publicó, no instaló y no ejecutó builds
ni la suite completa mientras la integración visual estaba en curso.

### Cambios y archivos

- **P54:** `core/official_links.py`, `bootstrap/lanctl.py`, Lua y referencias
  generadas. Opciones `-web/-github/-reference` y alias largos; URL completa
  legible en terminal y salida redirigida; únicamente destinos oficiales.
- **P35:** `core/gui_preferences.py`, `config.py`, `settings_catalog.py` y
  función aditiva `active_theme_extensions` en `plugins/manager.py`. Presets
  graphite/midnight/forest/violet/light; density, fontScale y reducedMotion.
  La configuración canónica v2 guarda un bloque `gui` de esquema 1. Un plugin
  de tema explícito añade solo sus tokens/componentes declarados; se informa
  `effectivePlugin`, `pluginTokens` y `pluginComponents`. La paleta incluida
  `lanctl.theme.default.palette` es base sustituible por el preset, pues
  aplicarla como overlay anulaba las cinco elecciones. No se modifican las
  preferencias guardadas al aplicar un plugin. Se corrigió el error de catálogo
  `'gui' is not in list` registrando la categoría y el mismo validador.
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
- **P51:** `core/updates.py`. Comparación SemVer y filtro por `draft=false`,
  `prerelease=false` y publicación efectiva, incluso con sufijos históricos.
  Se consulta un máximo acotado de páginas del repositorio oficial; reserva
  diaria persistente antes de red, también en fallos o consultas simultáneas.
  Recordatorio por versión y validación de enlaces incluso al leer caché.
  El adaptador GUI debe usar worker. Se contrastaron los campos y paginación
  con [GitHub REST](https://docs.github.com/en/rest/releases/releases#list-releases)
  y la comparación con [SemVer](https://semver.org/). No se descarga ni instala.
- **P66 «Dimensiones»:** `core/rack_dimensions.py`, `apps/rack/service.py`,
  `apps/rack/cli.py`, `apps/wire/gui_service.py`, `apps/wire/idf/database.py`
  y `apps/wire/models/rack.py`. Enteros 4–52 U y anchos 10/19/21/23. Altura
  canónica `data.units`, ancho en `data.rackDimensions` esquema 1. Las bases
  antiguas conservan valores inválidos o desconocidos con advertencias; solo
  una edición explícita los corrige, manteniendo alias heredados coherentes.
  La transacción compartida impide reducir por debajo de los equipos y sus
  frentes de varias U. LANRACK añade `dimensions ID --units U --width-inches W`.
- **P45/P46:** `core/installation.py`, `plugins/selection.py`, `builtin.py` y
  `packaging/inno/LANCTL.iss`. `setup-defaults` guarda una vez la elección de
  tema/plugins; una actualización conserva selección, configuración y registro
  de permisos. Los plugins omitidos no reaparecen por bootstrap; el tema base
  sigue obligatorio. El ejemplo incluido ya no reescribe manifiestos idénticos
  en cada inicio. El instalador ofrece selección individual y cinco previews;
  su compilación/certificación corresponde a la fase de integración.
- **P47, alcance seguro:** `core/first_scan.py`, entrada CLI LANIP, orquestador
  e instalador. `post-install [--first-scan]` exige usuario normal, deja una
  petición de confirmación antes de abrir LANIP y nunca inicia sondas. La
  petición caduca tras 24 horas y se consume una vez. `scan_choices` no inventa
  interfaces ni máscaras; el escáner usa las rutas del sistema. Falta enlazar
  realmente una interfaz a todas las sondas: REF-P47-interface.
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

Resultado consolidado de 23 módulos de pruebas relacionados: **281 pruebas y
11 subpruebas aprobadas en 36,91 s**. Incluye regresiones de los diez archivos
nuevos `test_official_links`, `test_gui_preferences`, `test_activity`,
`test_log_tui`, `test_diagnostics`, `test_updates`, `test_rack_dimensions`,
`test_installation_preferences`, `test_first_scan`, `test_clink_integration`,
además de plugins, permisos/firmas, migración, configuración, coordinación,
IDF/modelos, launchers, distribución, Clink y errores existentes.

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

**Fuentes de AUDITOR listas para integración**; GUI-DESIGN ejecuta la suite
completa con cobertura, pruebas visuales/nativas, recursos y un único build.
No se atribuyen aquí resultados finales que aún no hayan terminado.

P34 requiere REF-P34-runtime: el host no puede detener de forma segura hilos
arbitrarios de un plugin trusted ya cargado en su propio proceso. El diseño
previo a implementarlo debe introducir runtime cancelable propiedad del host,
RPC versionado, concesiones por revisión, validación antes de cada operación,
retirada de callbacks y cierre con plazo, sin mantener locks durante callbacks
externos. Implica cambios de arquitectura y compatibilidad, no una notificación
de GUI. P34 permanece crítica y abierta.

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
## Integración coordinada de pendientes GUI — 17/10/2026

GUI-DESIGN implementa la presentación y los adaptadores de escritorio; AUDITOR
entrega servicios, modelos, CLI/TUI e instalador. El reparto y las dependencias
se registran en `docs/GUI-AUDITOR-COORDINATION.md`.

- P35: cinco temas, vista previa/cancelación, persistencia, sincronización entre
  ventanas, densidad, escala de texto y reducción de animaciones. Los overrides
  de plugins conservan el tema base y se retiran sus estilos de componente.
- P49/P53: botón Registros en LANIP para la TUI, actividad y registros en LANMON
  con pausa, filtros y límites. Transporte con sesión/proyecto/origen reales;
  se conserva el buffer local hasta transmitir y el historial tras cerrar la
  sesión. Reloj retirado solo del pie de LANCTL.
- P51/P54: consulta de actualizaciones fuera del hilo de interfaz, revisión
  manual, versión/novedades, recordar después y navegador explícito. Web,
  GitHub y Referencia comparten destinos con los comandos CLI/TUI.
- P52: Report a bug en las seis ventanas nativas; errores agrupados con
  origen/código/ID; borrador en LANMON con sesión, selección de evidencias,
  campos editables, anonimización y vista previa antes de abrir GitHub o
  exportar Markdown. No se publican incidencias automáticamente.
- P66 «Dimensiones»: creación y edición en LANRACK, lectura en LANWIRE desde
  el mismo inventario. Altura estricta 4–52 U y ancho 10/19/21/23 pulgadas;
  advertencias sobre datos heredados sin normalizarlos a escondidas. Las skins
  y sus puertos decorativos se conservan.
- P47: confirmación de interfaz IPv4, CIDR con máscara real y perfil antes de
  sondear. Se valida el origen con el Core y se comunica el alcance ICMP/ARP;
  DNS y descubridores externos se omiten con aviso. Sin interfaces o tras un
  error de escaneo, la solicitud sigue pendiente y permite reintentar. El
  selector habitual también permite recuperar las rutas del sistema.

Verificación de fuentes: trece regresiones nuevas con servicios reales y
navegador Edge aprobadas en 18,25 s tras las últimas correcciones; además pasan
las regresiones combinadas de interfaces, topología/CPD y skins
aprobadas. También pasan el arranque/cierre nativo de LANIP y de los cuatro
launchers y la coordinación nativa de los cuatro botones de LANCTL.

La suite integral y el paquete final se registran al concluir esta integración.
Estas pruebas no certifican P34, P40/P42, P50, los transportes restantes de P47 ni
P32 en plataformas externas. Esos pendientes mantienen su estado explícito.

### Correcciones tras la primera suite integral — AUDITOR

La primera ejecución integral de GUI-DESIGN terminó con 1.166 pruebas y 644
subpruebas aprobadas, un caso omitido y seis fallos. Tres pertenecían a la
interfaz y los corrige GUI-DESIGN; los tres no visuales quedan resueltos:

- La plantilla RK-00 ahora declara las mismas dimensiones que persiste la
  creación (18 U, 19 pulgadas). `sample_topology.py` conserva la idempotencia
  con muestras antiguas sin añadir dimensiones a sus datos; sigue rechazando
  modificaciones reales. Pruebas de repetición, conservación y conflicto.
- `settings_catalog.py` añade GUI al final de las categorías para conservar
  la numeración previa: la opción 8 sigue siendo LANIP. La prueba original de
  navegación pasa sin cambiar su secuencia.
- La prueba de expansión de variables usa un directorio personalizado y ya
  no lo confunde con el valor histórico que Windows redirige a Documentos.
  `test_project_paths.py` cubre también la falta de Known Folder; el código de
  producción y el contrato de redirección permanecen iguales.

Además, `event_view.py` reconoce `GUI_ACTIVITY` esquema 1 emitido por la GUI
con nivel entero 1–59, manteniendo el mensaje y su origen. Los éxitos no se
convierten en ErrorEvent. La regresión escribe mediante el logger real y
comprueba lectura incremental, filtrado TUI e histórico; un marcador incluido
en el texto del mensaje no sustituye al marcador externo. Los datos malformados
siguen visibles, sin asignarles un nivel inventado.

Evaluación de impacto: medio para la comparación de muestras y navegación,
bajo para el lector y aislamiento de pruebas. No se cambian IDs públicos,
firmas de métodos ni rutas de producción. Verificación enfocada ampliada:
**147 pruebas aprobadas en 14,95 s**, incluyendo TUI física, dimensiones,
configuración, rutas y seguimiento de registros. Evidencia local:
`.tool-reports/auditor-20261017/integration-followup.xml`.
Ruff, referencias CLI/web e higiene correctos; catálogo regenerado y comprobado
con **1.390 puntos**. Fuentes no visuales congeladas de nuevo para repetir la
suite integral y el build bajo responsabilidad de GUI-DESIGN.

## Segundo ciclo AUDITOR — 17/10/2026

Validación y orden: primero el acceso de plugins al Core y la limpieza de runtimes
(P34, riesgo crítico); después origen del primer escaneo (P47, alto); herramientas
de desarrollo P67/P68 cuando las fuentes estén congeladas. GUI-DESIGN conserva
la propiedad de las vistas y sus adaptadores. Se mantienen IDs y versión
0.3.4-alpha.1; no se fusionan PR ni se publican ramas o instaladores.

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

Cambios en `core/network_interfaces.py`, `core/first_scan.py`, servicios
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
| Dependencias GUI ausentes en CI | `.github/workflows/ci.yml`, `tests/test_distribution.py`; extra `gui` ya usado por Release | Medio; evita que pruebas de confianza fallen por `webview` ausente | CI instala `dev,gui`; regresión de distribución pasa |
| Diagnóstico y plataforma | CI/Release; JUnit/logs y job Windows 3.10/3.11 | Medio; evidencia descargable tras un fallo, sin bajar cobertura Linux del 60 % | Definiciones preparadas; ejecución nueva remota pendiente de integración |
| Cabeceras HTTP | `apps/access/https_server.py`, `tests/test_http_session_headers.py` | Alto; impide valores de cookie/cabecera inyectados por adaptadores o MIME del sistema | Seis IDs malformados rechazados por HTTPS real; tres recursos conservan MIME seguro |
| Pruebas SSH | `tests/test_access.py`; claves Ed25519 efímeras del servidor de prueba | Medio; cliente rechaza servidores con una clave distinta | Dos `AutoAddPolicy` retiradas; pruebas de acceso pasan |
| Salidas de metadatos | `tests/test_lanaccess_manager.py`, `tests/test_hygiene_output.py` | Alto por sensibilidad del almacén; no cambia el contrato de salida | List/show/doctor/settings/protocol y diagnóstico TUI no imprimen contraseña; higiene no imprime el token detectado |
| Fuga real en alta de usuario remoto | `apps/ip/interfaces/cli/commands/access.py`, `tests/test_access_cli_output.py` | Alto; el `asdict` anterior imprimía `passwordHash` en stdout | Proyección explícita conserva metadatos y clave/tipo `passwordHash`, ahora vacía; `passwordConfigured` es aditivo. Pruebas con contraseña y SSH, autenticación persistida y campo privado futuro |
| Canal estable | `.github/workflows/release.yml`, regresión de distribución | Medio; el nombre «experimental» y `make_latest:false` eran incondicionales | Solo el canal experimental conserva esa etiqueta; estable tiene nombre propio y puede ser última versión |
| Herramientas P67/P68 | `pyproject.toml`; Python 3.10.11, Coverage 7.10.6/7.16.2, Ruff 0.17.0 | Medio; comparación sobre fuentes idénticas, sin relajar reglas | Ambas suites: 1.208 pruebas y 645 subpruebas correctas; cobertura idéntica 69,3568 %, umbral 60 % |

La comparación completa termina en 182,07 s con Coverage 7.10.6 y 189,55 s con
7.16.2. Ambas registran 19.740 líneas cubiertas de 27.055 y 5.243 ramas cubiertas
de 8.966, sin diferencias de cómputo. Un caso de framing IPC POSIX se omite en
Windows y 21 pruebas `legacy_gui` se excluyen según la configuración existente.
Se adopta Coverage 7.16.2; Ruff 0.17.0 comprueba 483 archivos. El entorno no
presenta dependencias rotas. Los XML JUnit, JSON de cobertura y huellas de fuentes
se conservan localmente en `.tool-reports/tool-upgrades/`.

El nuevo job Windows activa también `LANCTL_GUI_BROWSER_TESTS=1`, instala
Playwright 1.63.0 (la misma versión verificada localmente, compatible con Python
3.10) y usa Microsoft Edge incluido en la
[imagen oficial Windows 2022](https://github.com/actions/runner-images/blob/main/images/windows/Windows2022-Readme.md).
Así esas regresiones no quedan omitidas en todas las plataformas de CI.

Se reprodujo el comportamiento anterior de cookies en el nuevo caso de prueba:
respondía 200 ante un identificador con CRLF; con el validador responde 400 y no
emite la cabecera inyectada ni la cookie. El contrato normal usa UUID y sigue
funcionando. La API pública de HTTPS y los IDs de eventos no se modifican.
Regresiones enfocadas: 59 pruebas de acceso/distribución/credenciales y otras
9 de salidas/higiene pasan. `pip-audit . --strict`: ninguna vulnerabilidad conocida.

### Resultados remotos comprobados

- [Release 39052546460](https://github.com/CctrGy/LANCTL/actions/runs/39052546460):
  éxito de validación, Windows y Linux amd64/arm64 sobre `4ca563d`.
  Los fallos anteriores de dependencia GUI, fixture de plataforma, arranque
  frío y comprobación de permisos del sentinel ya tienen una ejecución posterior
  correcta. No equivale a validar el candidato local posterior.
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

Se creó la [PR 26 en borrador](https://github.com/CctrGy/LANCTL/pull/26), desde
`codex/stable-readiness-20261017`, con copia aislada y comprobada de las fuentes;
`main`, `experimental-gui`, tags y ramas estables no se modificaron. El
[análisis de seguridad del candidato](https://github.com/CctrGy/LANCTL/actions/runs/39068885618)
completa dependency-review y CodeQL correctamente. Se inspeccionaron los SARIF
de `main` (1952995019) y de la PR (1973832502): en el candidato figura #6 con
origen `user.passwordRotatedAt`, una fecha opcional de metadatos. El hash real
ya no sale; el JSON conserva su clave como string vacío. No se cambia el
contrato de fechas ni se renombra código para esquivar el analizador.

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

GUI-DESIGN completó la compilación y comprobación nativa de los seis launchers.
Se verifican independientemente las 386 entradas congeladas y la huella del
instalador local: 135.487.663 bytes, SHA-256
`5401cb5a085c4cf8fa2b86dbb9270e72f6a45ff0cfdfbdbf1c4ce113626bde3a`.
El resultado está en `dist/gui-current/LANCTL-0.3.4-alpha.1-gui-setup.exe`.
Los seis binarios incluyen los recursos/módulos actuales y pasan apertura,
icono, IPC y cierre; los datos de prueba están aislados. No se ha instalado ni
publicado ese instalador en el equipo del usuario. La certificación remota de
instalación y paquetes continúa mediante el workflow manual, que excluye el
job de publicación por exigir un evento `push`.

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

La siguiente [ejecución CI](https://github.com/CctrGy/LANCTL/actions/runs/39069631762)
de `4193664` completa correctamente Linux y Windows Python 3.10/3.11 con las
regresiones de navegador activadas en Windows. El
[workflow manual de distribución](https://github.com/CctrGy/LANCTL/actions/runs/39069158807)
de `2b8494a` también finaliza correctamente: Windows instalado/actualizado/
desinstalado conservando datos, portable con los seis launchers y exclusión de
GUI duplicada, paquetes nativos Linux amd64 y arm64 con instalación/actualización/
desinstalación. El job `release` se omite; no crea tags ni publicaciones.
Estos resultados preceden a la corrección nativa Clink y a los previews P45,
por lo que se repiten las comprobaciones pertinentes sobre el siguiente corte.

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

El supuesto bloqueo de cierre LANIP fue un fallo del harness: usaba proyectos
reales y pipes sin consumir. GUI-DESIGN comprobó cierre nativo y código de salida
0 con directorio temporal y salida a archivo; no necesitó cambiar la aplicación
por esa observación. P34/P47 están integrándose con sus avisos y selector real.

La regresión adicional de codificación reproduce el fallo con salida UTF-8 y
CP1252 como codificación predeterminada de Windows. Se declara UTF-8 en las
dos llamadas Clink. La prueba pasa tras fallar antes; Clink 1.9.34 real confirma
registro repetido y retirada de una ruta con espacios y «é», restaurando el
registro original. La suite completa anterior a este último ajuste pasó
1.241 pruebas, 645 subpruebas y una omisión, con cobertura 69,8801 %.

### P71.4: validación y plan de cuenta inicial en Setup

Solicitud humana nueva recibida mediante GUI-DESIGN: el instalador no pide
crear las credenciales de acceso remoto. Se adelanta exclusivamente ese punto
de P71, sin incorporar el resto de la reorganización del instalador.

- Objetivo: ofrecer un asistente local para la primera cuenta administrativa
  LANACCESS del servicio; preservar todas las cuentas de una actualización.
- Archivos: `apps/access/remote_setup.py`, parser `manager_cli.py`, regresiones,
  Clink y referencias. GUI-DESIGN posee `gui/remote-setup.{html,css,js}` e Inno.
- Dependencias: `AuthenticationService`, `AccessStore`, bloqueo entre procesos,
  privilegios del SO, WebView2 y ACL de la carpeta del servicio aplicadas antes
  del asistente. Ventana independiente después de copiar los ejecutables.
- Riesgo alto: confundir el perfil de quien acepta UAC con el almacén del
  servicio o filtrar secretos por argv/logs. La ruta procede de Windows y se
  rechazan redirecciones/configuraciones personalizadas incompatibles.
- Contrato: comando aditivo `lanaccess remote-setup`; puente local limitado a
  estado, creación inicial y cierre. Contraseña/confirmación solo en memoria;
  hash Scrypt mediante el servicio existente; ninguna contraseña predeterminada.
- Impacto: no modifica autenticación ni cuentas existentes, no abre listeners,
  no habilita SSH/HTTPS ni toca firewall. La creación concurrente se serializa.
  Cancelación/silencioso permiten instalar sin configurar acceso remoto.
- Verificación prevista: no administrador, validación, duplicado, concurrencia,
  actualización, rutas, ausencia de secretos, contrato parser, navegador y
  suite completa; repetir CI y distribución después de integrar GUI-DESIGN.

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

El Setup local se reconstruye sin ejecutar el instalador: Inno retorna 0 y
produce `dist/gui-verified/LANCTL-0.3.4-alpha.1-gui-setup.exe`, 135.699.318 bytes,
SHA-256 `54b71767a472d4d0da8fb7fd64ba1ce289a749f5505dede980e0280e6fd936e5`.
Se verifican las 398 entradas del manifest congelado; los seis ejecutables
contienen los 32 recursos y 17 módulos esperados y el parser `remote-setup`.
La última prueba nativa de ventanas se interrumpe por Escape del usuario y
queda pendiente; no se declara éxito por el mero arranque. Las cuentas reales
y el control UAC no se modifican. El artefacto local es experimental y procede
del checkout compartido; los paquetes de certificación se generan desde el
commit limpio de la PR en los runners de GitHub.

### Último caso de plataforma del asistente

La revisión posterior encuentra un fallo en `remote-setup` fuera de Windows:
intentaba importar WebView antes de rechazar la plataforma, por lo que una
instalación Linux sin GUI terminaba con `ModuleNotFoundError`. Se reproduce
con una prueba que impide cargar WebView; después se rechaza con `ValueError`
antes de importar la interfaz, conservando el manejo CLI existente. Cambian
únicamente dos líneas del adaptador, una regresión y el catálogo (1.435 puntos).
Pasan 35 pruebas enfocadas, Ruff, formato, referencias e higiene. Se repiten
CI y distribución sobre esta corrección; los resultados de `3a02230` anteriores
se conservan como evidencia del corte previo, sin atribuirlos al nuevo commit.

La suite completa del código `7a60daa`, con navegador y compatibilidad heredada,
termina con **1.270 pruebas, 645 subpruebas correctas y una omisión POSIX**,
en 189,71 s; cobertura **69,9160 %**. CodeQL completo 39071435601 produce el
análisis 1973914868 (43 reglas, sin errores/advertencias del motor), con los
mismos diez resultados de metadatos inspeccionados y ninguna alerta nueva.
El instalador local documentado antes corresponde al corte `3a02230`; los
paquetes del código final se reconstruyen en 39071434470, sin publicación.

### Cierre de verificación del candidato 7a60daa

- [CI 39071429147](https://github.com/CctrGy/LANCTL/actions/runs/39071429147):
  **correcto** para Linux y Windows Python 3.10/3.11. Cada job Windows pasa
  1.249 pruebas y 645 subpruebas; una omisión y 21 heredadas excluidas por su
  configuración, ya incluidas en las 1.270 de la suite local.
- [Seguridad de la PR](https://github.com/CctrGy/LANCTL/actions/runs/39071428973)
  y [análisis completo](https://github.com/CctrGy/LANCTL/actions/runs/39071435601):
  **correctos**, sin nuevas alertas respecto al análisis inspeccionado.
- [Distribución 39071434470](https://github.com/CctrGy/LANCTL/actions/runs/39071434470):
  **correcta** en Windows x64, Linux amd64 y Linux arm64 nativos. Incluye
  instalación, actualización y desinstalación conservando datos. Windows pasa
  además seis launchers portables, preferencias CLI/TUI/GUI, override explícito
  CLI, bloqueo de GUI duplicada, restauración y cierre independiente.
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

Archivos de ejecución: `core/config.py`, `core/session.py`, nuevo
`core/project_context.py`, `core/projects/workspace.py`; adaptadores
`suite/gui.py`, `suite/gui_support.py`, `suite/launcher_gui.py`; LANIP GUI,
CLI y TUI; integración de llamadas/refresco en `gui/app.js`, `desktop.js`,
`launcher.js` y `suite.js`. No cambia el esquema del inventario físico ni se
introduce una copia del IDF en el VLF. Se conservan overrides explícitos de
arranque y no se redirigen servicios del sistema a datos de otro usuario.

Pruebas añadidas/actualizadas en `tests/test_project_sync.py`,
`test_coordination.py`, `test_settings_catalog.py` y `test_backlog_projects.py`:
seis launchers en procesos separados, seis adaptadores GUI vivos, formulario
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

Alcance autorizado: P74, P76, P77, P78, P82, P66 y P88. GUI-DESIGN estaba
inactivo al comprobarlo; se conservan sus modificaciones existentes.

| Orden | Objetivo | Módulos y archivos principales | Dependencias | Riesgo e impacto |
|---|---|---|---|---|
| 1 | P74/P77: ubicación versionada y ocupación única | Core `physical_placement.py`, IDF `database.py`, `wire/gui_service.py`, `rack/skins.py` | Dimensiones P66 existentes | Alto: compatibilidad de datos antiguos y todas las escrituras |
| 2 | P76/P78: mover y alojar equipos en bandejas | `rack/service.py`, `suite/launcher_gui.py`, pruebas de inventario | Paso 1; revisión transaccional existente | Alto: concurrencia, puertos y enlaces que deben conservarse |
| 3 | P82/P66: editar desde la vista y reflejar las ubicaciones | `gui/wire-gui.js`, `physical-gui.js`, editor físico compartido; CLI/TUI de rack y wire | Pasos 1–2 | Medio: formularios, selección, representación multi-U |
| 4 | P88: selección central y proyecto informativo | GUI principal existente; `desktop.js`, `launcher.html/js`, `wire-gui.js` | Sincronización Core y guardas por operación ya implementadas; acceso LANCTL existente | Alto: evitar que el nombre y los datos pertenezcan a proyectos diferentes |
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
  Reflejo en ambas GUI y representación/edición de ocupación en TUI. La revisión
  transversal de las restantes interfaces de P82 queda separada de este alcance.
- P66: se conservan dimensiones y catálogo de frentes; ocupación unificada hasta
  52 U, sin permitir recortar equipos al reducir el armario.
- P88: selectores secundarios retirados de las GUI de los launchers; nombre
  informativo en el pie de los cinco y selección desde LANCTL. Se conserva la
  API anterior y el acceso coordinado a LANCTL. No se migra `physicalDatabase`
  al VLF. Falta reconstrucción/validación nativa de instalables para su entrega.

Conflicto estructural resuelto: el `layout` antiguo podía mantener un equipo en
su U anterior tras moverlo. La TUI usa ahora su ubicación real; los dibujos de
bandeja se convierten explícitamente, sin inventar identidades para dispositivos.

Pruebas nuevas: `test_physical_placement.py` y `test_physical_placement_gui.py`.
Verifican enlaces toma-panel, independencia, altura, solapamiento, concurrencia,
revisión obsoleta, bandejas, conversión, reapertura, CLI/TUI y las cinco GUI en
Edge sin ventanas visibles. Se actualiza una expectativa antigua que permitía
seleccionar proyecto en LANWIRE para reflejar el criterio actual de P88.


Revisión adicional de P88: los entrypoints de LANRACK, LANWIRE y LANACCESS
pasaban las rutas predeterminadas como overrides explícitos a la GUI. Esto
podía mantener un almacén anterior aunque cambiase el contexto. Se distingue
ahora un argumento explícito de un valor predeterminado, conservando los defaults
públicos de los parsers y el comportamiento CLI. Prueba de regresión por cada
entrypoint, con ruta predeterminada y explícita; LANACCESS incluye el almacén.

Se corrige también la actualización indiscriminada de `updated_at` al borrar un
registro físico: solo cambian las revisiones de los registros realmente afectados.
La regresión fuerza otra fecha para detectar el fallo sin depender del reloj.


Archivos de implementación de este bloque:

- `src/lanctl/core/physical_placement.py` (nuevo); `src/lanctl/apps/rack/service.py`,
  `skins.py`, `cli.py`; `src/lanctl/apps/wire/idf/database.py`, `gui_service.py`,
  `cli/main.py`, `tui/editor.py`, `tui/detail.py`.
- `src/lanctl/apps/suite/launcher_gui.py`, `gui_support.py` y
  `src/lanctl/apps/access/manager_cli.py` (arranque que sigue la selección global).
- `gui/physical-editor.js` (nuevo), `physical-gui.js`, `wire-gui.js`,
  `launcher.js`, `launcher.html`, `app.js`, `desktop.js`, `index.html`.
- `tests/test_physical_placement.py`, `test_physical_placement_gui.py` (nuevos);
  regresiones añadidas a `test_project_sync.py` y expectativas actualizadas en
  `test_launcher_gui.py` y `test_desktop_browser.py`.
- `packaging/clink/lanctl.lua`, referencias generadas CLI/web, `errorList.txt`,
  `docs/LAUNCHER-GUI.md`, este informe y `docs/BACKLOG.md`.

Se preservan los cambios previos del workspace. La validación corresponde a las
fuentes locales de `experimental-gui`; no implica una ejecución nueva de GitHub
Actions, integración en `main` ni actualización de los ejecutables instalados.


### Resultado final verificado — 18/10/2026

- Suite completa sobre el estado final, con navegador Edge habilitado y pruebas
  GUI históricas incluidas: **1.313 passed, 645 subtests passed, 1 skipped** en
  233,68 s. La omisión es `test_partial_ipc_frame_cannot_bypass_activation_timeout`,
  exclusiva de framing parcial de pipes POSIX; este host es Windows.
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
- Evidencia local ignorada por Git: `.tool-reports/rack-verified.log`,
  `rack-verified.xml`, `rack-verified.coverage`, `rack-verified-coverage.json`,
  `rack-verified-bandit.json`, `rack-contracts.json` y `physical-placement.png`.
  La ejecución `rack-verified` es la evidencia final; los intentos anteriores
  documentaron una expectativa GUI sustituida y el fallo de revisiones al borrar,
  ambos corregidos y comprobados en esta ejecución.

Pendiente: CI nueva de GitHub y reconstrucción/validación de los instalables;
P82 fuera de las vistas físicas conserva su revisión transversal. Siguiente tarea
GUI recomendada: P81. No se modifican los bloqueos de publicación estable ajenos
al alcance ni se publica una nueva versión desde estas pruebas locales.

## P81 · Validación y plan — 20/10/2026

Objetivo: simplificar el detalle de LANRACK y adaptar su escala visual al espacio
disponible, conservando las dimensiones físicas y la edición existente.
P66 y P74/P76–P78 ya aportan dimensiones, ocupación y bandejas; no hay una
dependencia de datos pendiente. GUI-DESIGN figura inactivo al comprobarlo.

- Archivos previstos: `gui/physical-gui.js`, `gui/rack-skins.js`,
  `gui/launcher.css`, pruebas de navegador de frentes y adaptación del rack.
- Dependencias directas: composición de `render`, detalle físico compartido y
  `rack-dimensions.js`. Indirectas: editor de bandejas, refresco de proyecto y
  estilos globales. Se conservarán los adaptadores y las acciones de edición.
- Riesgo **Medio**: altura disponible, solapamientos, frentes multi-U y controles
  en ventanas pequeñas. El ajuste tendrá un mínimo legible y desplazamiento
  vertical cuando todas las unidades no quepan; no alterará datos del inventario.
- Orden: cabecera compacta y navegación; escala automática sin deslizador;
  regresiones de redimensionado, preferencias anteriores y edición; suite
  completa y controles del repositorio; actualización del backlog.

Esta ejecución continúa en la rama de trabajo `experimental-gui`, conservando
los cambios previos. No modifica contratos Core, parsers ni formatos persistidos
de proyectos. P82 fuera de LANRACK/LANWIRE y la entrega compilada de P88 siguen
siendo tareas distintas.

### Implementación y regresiones P81

- Cabecera compacta con nombre, ocupación y navegación visible al desplazarse;
  la descripción completa permanece en la ficha. Retirado «Abrir LANWIRE»,
  conservados los controles de actualización, altas, dimensiones y edición.
- `ResizeObserver` ajusta la altura visual de las filas mediante CSS, sin
  reconstruir formularios ni tocar el inventario. Mínimo de 30 píxeles por U
  y desplazamiento vertical para racks altos; se conserva la proporción de
  los equipos multi-U y un rótulo de texto legible independiente del SVG.
- La preferencia anterior de vista simple/frentes sigue siendo válida. El
  tamaño manual anterior se ignora y deja de guardarse.
- Cambian `gui/physical-gui.js`, `gui/rack-skins.js`, `gui/launcher.css`,
  `tests/test_rack_skins.py`, el helper de `test_physical_placement_gui.py`,
  el nuevo `test_rack_responsive_gui.py` y la documentación de LANRACK.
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

Suite completa con Edge y pruebas GUI históricas: **1.317 pruebas y 645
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

P81 terminado permite abordar el siguiente defecto comprobado. Objetivo:
editar frentes de equipos válidos de 9–52 U conservando la altura guardada.
Archivos: `gui/rack-skins.js` y `tests/test_rack_skins.py`. Dependencia directa:
`core.physical_placement.appearance`, cuyo rango 1–52 ya está validado y no se
modifica. Dependencias indirectas: capacidad del rack, colisiones y servicios
compartidos de guardado; no se duplicarán sus reglas en la GUI.
Riesgo **Medio**: alturas límite, SVG y datos existentes. Se comprobarán
previsualización, guardado/reapertura, límites y rechazo por falta de espacio,
conservando identidad, puertos y conexiones. Sin migraciones ni nuevas API.

### Implementación P89

El campo de altura y la previsualización de `gui/rack-skins.js` usan ahora el
rango existente 1–52 U. El guardado continúa pasando por el servicio compartido,
que valida espacio y ocupación; no se modifica ninguna regla ni API del Core.
Se añaden tres regresiones de navegador en `tests/test_rack_skins.py`, para
9, 12 y 52 U: frente completo, persistencia/reapertura, conservación de identidad,
puertos y cable real, rechazo de 0/53/1,5 U y de 19 U dentro de un rack de 18 U.
La prueba cierra el diálogo de error antes de corregir el dato y reintentar.

Pruebas relacionadas P81/P89 y ubicación compartida: **29 correctas** en
17,12 s (`.tool-reports/p89-targeted.log`). Los controles de formato, higiene,
referencias y catálogo siguen correctos.

### Resultado final combinado P81/P89 — 20/10/2026

- Suite completa, incluidas GUI históricas y Edge: **1.320 pruebas y 645
  subpruebas correctas**, una omisión, en **253,85 s**.
- Omisión: `test_partial_ipc_frame_cannot_bypass_activation_timeout`,
  «framing parcial de pipes POSIX», no aplicable a este host Windows.
- Cobertura combinada: **70,5093 %**, umbral del 60 % conservado.
- Ruff, formato (496 archivos), sintaxis JavaScript, higiene, referencias
  CLI/web, catálogo de 1.467 errores y `git diff --check` correctos.
  Bandit: cero hallazgos medios/altos y cero errores.
- Las firmas y los archivos de contratos Core revisados en P81 permanecen
  idénticos; P89 modifica únicamente dos límites de la GUI y sus regresiones.
  No se cambian parsers, IDs públicos ni formatos de datos.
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

GUI-DESIGN sigue inactivo. Se conservan la rama y las modificaciones anteriores.
P76–P78, P81/P89 y la guarda de proyecto P88 están disponibles en fuentes.
P69 sigue abierto para el catálogo de preferencias: P82 no ampliará ese catálogo
ni concederá acceso a ajustes internos o administrativos.

| Orden | Objetivo y archivos | Dependencias | Riesgo e impacto |
|---|---|---|---|
| 1 · REF-P82-inventario | Extraer la operación de edición revisada de `ip/interfaces/gui/desktop.py` a `core/inventory_editing.py`, conservando el adaptador y el historial | `GroupDatabase.edit_device_fields`, locks y validación existentes | Alto: evitar dos reglas distintas en LANIP y LANMON |
| 2 | Ficha editable en LANMON: `monitor/gui_service.py`, `suite/launcher_gui.py`, `gui_support.py`, `gui/record-editors.js` y `launcher.html` | Paso 1 y guarda de proyecto P88 | Alto: rechazar revisiones obsoletas y grupos protegidos; conservar muestras, eventos e identidad |
| 3 | Ficha editable de LANACCESS: `access/credential_service.py`, `access/gui_service.py`, los mismos adaptadores y editor GUI | Locks/cifrado existentes y P88 | Alto: conservar contraseña al editar usuario; cambio de secreto explícito, revisión del almacén y bloqueo |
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
- Los RPC aditivos se restringen a su launcher y al contexto de proyecto P88.
  La lista de permisos remotos no cambia. `gui/record-editors.js` conserva
  selección y filtros, avisa si mantiene una fila fuera del filtro y descarta
  respuestas de fichas cerradas antes de actualizar otros diálogos.
- Archivos: `core/inventory_editing.py`, `apps/ip/interfaces/gui/desktop.py`,
  `apps/monitor/gui_service.py`, `apps/access/{credential_service,gui_service}.py`,
  `apps/suite/{launcher_gui,gui_support}.py`, `gui/record-editors.js`,
  `gui/launcher.{html,css}`, `tests/test_view_editing{,_gui}.py`,
  `tests/test_launcher_browser.py`, este informe, `BACKLOG.md`,
  `LAUNCHER-GUI.md` y catálogo de errores generado.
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
- Suite completa final, incluidas pruebas GUI históricas y Edge: **1.344 pruebas
  y 645 subpruebas correctas**, una omisión, **274,35 s**. Cero fallos/errores
  en JUnit. La omisión corresponde a
  `test_partial_ipc_frame_cannot_bypass_activation_timeout`, framing de pipes
  POSIX no aplicable al host Windows.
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

GUI-DESIGN permanece inactivo. Se conservan la rama `experimental-gui` y las
modificaciones previas. P82 y P88 están disponibles en fuentes; el pie ya
presenta proyecto y navegación. No hay dependencia pendiente que impida retirar
el reloj. P69 mantiene su revisión de preferencias fuera de este alcance.

| Orden | Objetivo y archivos | Dependencias | Riesgo e impacto |
|---|---|---|---|
| 1 | Retirar el reloj en `gui/launcher.html` y su actualización en `gui/launcher.js` | Plantilla común de LANWIRE/LANRACK/LANACCESS/LANMON y P88 | Bajo: conservar el refresco de datos de cinco segundos que comparte el temporizador |
| 2 | Alinear `gui/launcher-prototypes.{html,js}` | Presentación aislada, sin persistencia | Bajo: evitar relojes residuales; conservar horas ilustrativas de eventos |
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
- Suite completa final, incluidas GUI históricas y navegador Edge: **1.352
  pruebas y 645 subpruebas correctas**, **296,51 s**, una omisión POSIX en
  Windows (`test_partial_ipc_frame_cannot_bypass_activation_timeout`).
  JUnit confirma cero errores y cero fallos.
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

Objetivo: completar las altas de LANWIRE desde el proyecto activo, con acciones
visibles para cable, rack y CPD, y conservar los tipos físicos existentes.
P81/P89 aportan el formulario CPD y dimensiones; P82 aporta edición compartida;
P88 aporta el contexto de proyecto y rechazo de formularios obsoletos. Están
disponibles en fuentes. GUI-DESIGN está inactivo; no se modifica su asistente.

| Orden | Módulos y archivos | Dependencias e impacto | Riesgo |
| --- | --- | --- | --- |
| 1 | `apps/wire/gui_service.py`, `apps/suite/launcher_gui.py`, `gui_support.py` | Reutilizar organización CPD y validación de extremos. Alta y conexión del cable en una única escritura bajo el bloqueo compartido. RPC CPD aditiva, exclusiva de LANWIRE y con guarda P88; mantener RPC LANRACK y permisos remotos. | Medio |
| 2 | `gui/wire-gui.js`, `physical-gui.js`, `physical-editor.js` | Acciones explícitas y formulario CPD común; extremos opcionales en altas de cables; mantener edición P82, cancelación y refresco compartido. Sin selector de proyecto. | Medio |
| 3 | `tests/test_wire_creation.py`, `test_wire_creation_gui.py` | Servicios reales y Edge sin ventanas: proyecto vacío/con datos, medios y puertos, rechazo atómico, permisos, cambio de proyecto, cancelación, feedback y guardar/reabrir. | Bajo |
| 4 | `docs/LAUNCHER-GUI.md`, backlog y catálogo generado | Suite completa, compatibilidad pública, referencias e higiene; separar cierre en fuentes de entrega compilada. | Bajo |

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

- Suite completa final, con GUI históricas y Edge: **1.352 pruebas y 645
  subpruebas correctas**, **315,35 s**, una omisión POSIX en Windows y **tres
  fallos conocidos REF-P84 (`xfail`)**. JUnit confirma cero fallos inesperados
  y cero errores. No se presentan esos tres casos como corregidos.
- Cobertura combinada **70,6798 %**, umbral del 60 % conservado. Evidencia:
  `.tool-reports/p84-final.{log,xml,coverage}`, `p84-final-coverage.json` y
  `p84-final-coverage.txt`.
- Ruff y formato de **501 archivos**, catálogo de **1.476 errores**, referencias
  CLI/web, higiene y diff correctos. Comparación SHA-256 final: los **284
  archivos Python de producción** conservan sus bytes. Se verifican **1.225
  firmas públicas** sin diferencias (`p84-contracts.json`).
- Cambios conservados de esta sesión: nuevo archivo de reproducciones
  `tests/test_physical_project_persistence.py`, aislamiento del estado del
  teclado en `tests/test_tui.py`, y actualización de `BACKLOG.md`, este informe,
  `KNOWN-ISSUES.md` y `LAUNCHER-GUI.md`. Ningún cambio de producción, permisos,
  contratos públicos, datos de usuario ni interfaz de GUI-DESIGN.

**Estado final: P84 bloqueado, no implementado. Siguiente tarea: REF-P84.**
Tras resolver y verificar esa dependencia se retoman las acciones de alta de
cables, racks y CPD en LANWIRE, seguidas por P85. No se ha compilado, instalado,
publicado ni ejecutado CI remoto, y no se declara una nueva versión estable.

## Reanudación del backlog — REF-P84, 21/10/2026

El usuario solicita continuar todas las correcciones pendientes. Se ejecutan
por dependencias, empezando por REF-P84; siguen P84–P87, diagnóstico P79/P80 y
los demás puntos disponibles. Las certificaciones de distribución y P40/P42
no se dan por resueltas sin entorno/evidencia o editor oficial autorizado.
GUI-DESIGN permanece inactivo; se conservan sus cambios existentes.

Plan concreto REF-P84 (riesgo Alto): añadir una entrada opcional versionada
`devices/physical.json` al VLF 1.0, manteniendo sus entradas obligatorias y APIs;
materializar `physical/idf.db` en cada workspace; incluir todo el documento IDF,
CPD y metadatos en huellas, locks, guardado y verificación posterior. VLF antiguos
sin entrada física abren un inventario vacío, sin adjudicarles la base global.
La base global histórica permanece intacta y su ruta se conserva para una
importación explícita. La migración no se ejecuta sobre datos reales durante
el desarrollo. Se pregunta al usuario por la preferencia de asociación.

Archivos previstos: nuevo adaptador `core/projects/physical.py`, `workspace.py`,
`save_policy.py`, `vlf.py`, configuración, pruebas de persistencia/compatibilidad
y documentación. Se reutilizan los validadores de dominio IDF/CPD; no se
introduce una segunda base ni reglas propias de GUI. Se comprueba aislamiento,
guardar/reabrir, corrupción, proyectos antiguos, inventario histórico intacto,
concurrencia y detección de cambios. Las tres regresiones REF-P84 deben pasar
sin `xfail` antes de desbloquear P84.

REF-P84 implementado en fuentes: las tres regresiones originales pasan sin
`xfail`; 14 pruebas específicas cubren además importación local explícita,
base histórica intacta, rechazo remoto, esquemas inválidos, corrupción sin
sobrescribir el VLF, proyecto nuevo vacío, migración de workspace antiguo con
cambios lógicos y escritura concurrente que continúa pendiente tras guardar.
El bloque previo de compatibilidad pasa 81 pruebas y 6 subpruebas (una omisión
POSIX y una GUI histórica deseleccionada en ese corte). Se realizará la suite
completa con navegador al cerrar este ciclo. P84 queda desbloqueado en fuentes.

La migración conservadora no importa automáticamente la base global. Su ruta
queda en `legacyPhysicalDatabase`; `project import-physical ARCHIVO.db` copia
solo a un proyecto vacío seleccionado explícitamente y deja el original intacto.
El comando se rechaza en remoto. CLI/web y Clink se actualizan para el comando
aditivo. Las firmas públicas existentes y el formato obligatorio VLF 1.0 se
conservan; `devices/physical.json` es una extensión opcional con esquema 1.

### Plan P85–P87 antes de modificar la topología

P85 depende de los editores P82, disponibles. El doble clic actual de equipos
ya abre datos en fuentes; se verificará con tipos reales y se homogeneizará
también para racks. Se conservan las acciones por clic derecho y la navegación
por controles de nivel. Archivos: `gui/physical-gui.js`, pruebas de navegador.
Riesgo Bajo; no cambia el inventario.

P86 reutiliza el dibujo de enlaces y añade `wirePrefs.cableLabels`, que hereda
la preferencia antigua hasta la primera elección explícita, sin ocultar los
identificadores de equipos. Añadir
alternancia explícita en la barra de topología con estado accesible, sin
relanzar layout ni cambiar datos. Archivos: `gui/physical-gui.js`, pruebas.
Riesgo Bajo; se conservan zoom, selección, posiciones y preferencias.

P87 depende de la interacción P85. Reducir el área de tomas de dos puertos
a aproximadamente una cuarta parte, manteniendo texto y puertos; usar una
única geometría para layout, hit-test, límites y anclajes DOM. Archivos:
`gui/physical-gui.js`, `gui/launcher.css`, pruebas de navegador. Riesgo Medio
por selección y cableado; verificar varias tomas, zoom y conexiones.

P84 pasa **28 pruebas** de servicios y navegador real (13,45 s): alta CPD/rack/
equipos/cable conectado, cancelación, edición CPD, feedback LANRACK y VLF reabierto;
ocho rechazos atómicos de extremos, contención por un puerto y guardas de launcher/
proyecto. Dos tests antiguos asumían base global al seleccionar un VLF: se
actualizan para exigir aislamiento y guardado antes del cambio, conservando
sus comprobaciones de edición/conexiones. Evidencia: `p84-creation.log`.
## P79/P80: validación y plan de corrección — 21/10/2026

Los registros locales confirman tres `KeyError('idf')` el 18/10 y el rechazo
de descarte compartido. No contienen traza de pila. La revisión localiza una
causa reproducible: el historial GUI acepta IP/IDF, pero `_edit_label` carece
de esas claves y deshacer/rehacer las omite. Esto afecta a edición, refresco,
finalización del escaneo y respuesta de guardado. P79 (riesgo medio) ampliará
las etiquetas y la restauración de campos, protegiendo lectura/verificación/
escritura con los locks existentes. Archivos: GUI `main.py`, pruebas de
regresión y catálogo. También se verificará la columna IDF inactiva en
`core/output.py`, cuya paleta está incompleta; es un defecto separado.

P80 (riesgo alto por datos compartidos) depende de P79 para verificar la
respuesta de guardado. El cierre con descarte debe conservar el workspace si
otra sesión lo utiliza, cerrar solo esta ventana y explicar ese alcance antes
de confirmar. Un descarte exclusivo restaura el VLF. Se reutilizarán el
coordinador, los locks y la protección existente contra recargas destructivas;
no se relajará el cambio de proyecto. Archivos: `projects/workspace.py`,
GUI `desktop.py`, `gui/desktop.js` y pruebas de sesiones/cierre. Guardar debe
persistir y verificar; cancelar o fallar no debe cerrar la ventana.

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

Los seis ejecutables Windows declaran `console=True`; ocultar su ventana una
vez arrancados no elimina el parpadeo. Mantenerlos conserva CLI/TUI, pipes y
códigos de salida. P73 añadirá un host gráfico Windows (`lanctl-window.exe`)
con lista cerrada de los seis launchers y primer escaneo opcional de LANIP.
Los accesos GUI de Setup y la apertura de GUI desde otra GUI usarán ese host.
No se cerrará ni ocultará una consola ya abierta. Riesgo medio, dependencias:
PyInstaller, bootstrap existentes, singleton/contexto P88 y empaquetado
Windows/portable. Archivos: nuevo adaptador `bootstrap/gui.py`, entrada
PyInstaller, `LANCTL.spec`, `suite/processes.py`, Setup/build y pruebas.
Los errores de arranque conservarán diagnóstico y notificación visible cuando
no exista consola. La certificación nativa de instalables sigue en P32/P73.

## Resultado del ciclo y revisión de dependencias — 21/10/2026

- REF-P84/P84: adaptador `projects/physical.py`, workspace/guardado/VLF y
  configuración, importación CLI y Clink, servicios LANWIRE y acciones GUI.
  17 regresiones físicas incluyen las tres reproducciones anteriores, migración
  explícita, corrupción, concurrencia, pérdida del archivo sin recreación vacía
  y `automatic.allChanges` desde GUI. La base antigua real no se ha tocado.
- P79: reproducción `KeyError('idf')` y `KeyError('ip')` al consultar historial;
  etiquetas y deshacer/rehacer corregidos en GUI `main.py`. La prueba conserva
  datos a través de escaneo/guardado/reapertura. Paleta inactiva IDF corregida
  en `core/output.py` con variantes de ancho y color. 42 pruebas relacionadas.
- P80: coordinación en `projects/workspace.py`, cierre GUI y decisión en
  `save_policy.py`; nueve combinaciones de cierre, fallo de guardado y aviso
  de alcance compartido en navegador. No se elimina la protección contra
  sustituir un workspace usado por otra sesión.
- P85/P86/P87: `physical-gui.js`, `physical-editor.js`, CSS y regresión con API
  real; doble clic directo, navegación explícita al interior, nombres de cables
  independientes y tomas de 120×64 con puertos/anclajes verificados a varios zoom.
- P70/P73: Setup, host `bootstrap/gui.py`, entrada de empaquetado, spec,
  `suite/processes.py` y script Windows. 47 pruebas relacionadas; PyInstaller
  compila el host, PE confirma subsistema GUI 2 frente a consola 3. Inno compila
  con código 0. Artefacto **solo de comprobación estructural**: contiene seis
  ejecutables anteriores y el host nuevo, no una entrega validada de las siete
  aplicaciones. No se ha instalado ni ejecutado el recorrido elevado.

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

GitHub consultado el 21/10: el último workflow publicado de experimental-gui
es [39052546460](https://github.com/CctrGy/LANCTL/actions/runs/39052546460),
correcto sobre `4ca563d`; el fallo previo `39051944590` queda antes de ese
resultado correcto. El conector no devuelve ejecuciones de PR para el HEAD
local `581c5a3`. Esto no certifica los cambios locales sin publicar. Se
conserva por separado la evidencia multiplataforma `39071434470` del ciclo
anterior sobre `7a60daa`; no se atribuye a las fuentes de este ciclo.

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
El guardado explícito VLF y el automático de las GUI están comprobados; no se
extrapola esa garantía a todas las interfaces.

### Corrección de la responsabilidad del cierre P80

La revisión detectó una carrera adicional: después de que la GUI resolviera
guardar o descartar, el `finally` de CLI podía ejecutar de nuevo el guardado
sobre un proyecto diferente seleccionado entretanto. Se interrumpió la tercera
ejecución integral para corregirlo; ese intento no cuenta como suite superada.
`apps/ip/interfaces/cli/main.py` deja el cierre a la GUI cuando delega en ella,
pero mantiene la parada del temporizador. `desktop.py` no deja una respuesta
global pendiente para otra sesión. Se conservan los cierres CLI/TUI.

Las regresiones ejecutan `main(["--gui"])`, resuelven el cierre, activan un
segundo proyecto y dejan un cambio sin guardar en él. Ambas decisiones mantienen
ese cambio pendiente y el inventario guardado intacto. Con los casos de raíz
personalizada, errores nativos y políticas de guardado pasan 40 pruebas
relacionadas. Catálogo y referencias se regeneran después de esta corrección;
la siguiente ejecución completa utiliza esas fuentes sin modificaciones.

## Correcciones locales P90/P96/P101 — 26/10/2026

Trabajo realizado sobre el checkout local `codex/experimental-gui-local`,
versión `0.3.4-alpha.1`; sin publicación ni cambio de versión.

### P90: puente nativo

Reproducción aislada con Python 3.14 y pywebview 6.2.1/Qt en Linux: los seis
adaptadores recibían cero argumentos al invocar desde JavaScript
`project_call(context, "project_state", [])`, con el mismo `TypeError` del
reporte. El generador de pywebview utiliza los nombres posicionales Python
como parámetros de `new Function(...)`, y su cuerpo serializa
`Array.prototype.slice.call(arguments)`. El parámetro llamado `arguments`
ocultaba ese objeto con la lista de argumentos de la acción. Para una acción
sin argumentos enviaba `[]`; con un argumento enviaba solo ese argumento.

`GuiSupportMixin.project_call` utiliza ahora `action_arguments`. Mantiene
el alias Python `arguments=` como parámetro solo por palabra clave, que no
se incorpora a los parámetros JavaScript. Conserva el sobre RPC posicional,
la lista de acciones permitidas, el bloqueo y `require_project(expected)`.

Evidencia reproducible:

```sh
QT_QPA_PLATFORM=offscreen QTWEBENGINE_DISABLE_SANDBOX=1 \
  .venv/bin/python tests/gui_project_bridge_smoke.py
```

Resultado: **6 launchers correctos**, cargando sus páginas reales y usando
su función JS `call` y el puente Qt, con datos temporales. También se rechazan
contextos obsoletos y métodos no autorizados. El entorno offscreen comprueba
el puente nativo, no el gestor de ventanas ni el foco del escritorio.

**Límite de cierre:** pendiente la matriz completa de escaneo, guardado,
reapertura y decisiones de cierre con/sin cambios y sesiones concurrentes,
y su comprobación nativa en Windows. No se atribuye a esta prueba cobertura
integral de P98/P99 ni de todos los flujos de P90.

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

- `tests/test_project_sync.py`, `test_gui_support.py`, `test_launcher_gui.py`,
  `test_suite_gui.py`, `test_desktop_gui.py`, `test_desktop_close_project.py`
  y `test_desktop_history_regressions.py`: **97 correctas, 8 omitidas**.
- `tests/test_gui_terminal_inventory_browser.py`: **2 correctas**, con
  `LANCTL_GUI_BROWSER_TESTS=1`. Para reutilizar Chromium instalado puede
  indicarse `LANCTL_CHROMIUM_EXECUTABLE=/ruta/al/ejecutable`.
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

- Actividad, coordinación, diagnósticos, rutas de proyecto, suite GUI, soporte
  GUI y sincronización: **83 correctas, 7 omitidas**.
- `tests/test_gui_terminal_inventory_browser.py`: **4 correctas** en Chromium.
- Smoke de páginas reales mediante Qt offscreen: **6 launchers correctos**,
  con rechazo de contexto obsoleto y método no permitido.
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
- `LANCTL_GUI_BROWSER_TESTS=1` con Chromium local: `test_manual_device_browser.py`
  y `test_gui_terminal_inventory_browser.py`, **5 correctas**. Búsqueda con Enter,
  cancelación, error/reintento, alta con MAC vacía y distribución a 1280/760/390 px.
- Prueba Qt/pywebview offscreen derivada de `gui_project_bridge_smoke.py`, en
  `/tmp/lanctl_native_manual_smoke.py`: páginas reales y guardas de los seis
  launchers, más `call('create_device', ...)` en LANIP con MAC vacía, IP de
  documentación e IDF AB-12; devuelve el elemento correcto. Solo datos temporales.
  El runtime emitió avisos Qt de Vulkan/limpieza y de actividad sin sesión GUI;
  la prueba terminó con código 0 y todas sus aserciones correctas.
- Ruff y formato de fuentes/pruebas afectadas correctos. Catálogo regenerado
  y comprobado (1.628 puntos); referencias CLI/web regeneradas y comprobadas;
  higiene y `git diff --check` correctos. La regeneración de referencias refleja
  también el formato argparse del Python 3.14 de este entorno.

No se han reconstruido instalables ni publicado una versión. La prueba nativa
fue offscreen; no certifica la interacción del gestor de ventanas ni Windows.
Los cambios ajenos que ya existían en el checkout se conservan.

## Integración del diseño de Settings GUI — 27/10/2026

Tras aprobar el prototipo GUI, el usuario solicita usarlo como subventana de
LANCTL y recuerda que hay muchas más preferencias. Se conecta el diseño al
catálogo completo de `settings_entries(SettingsContext("gui"))`: 69 entradas
actuales, representadas por 68 controles al deduplicar `access.remote`, cuyas
preferencias individuales se muestran todas. La política de preferencias
sigue ocultando rutas internas y opciones exclusivas de otras interfaces.

Nuevos `suite-settings.js` y `suite-settings.css`: modal independiente, pestañas
por categorías, búsqueda, etiquetas descriptivas, tipos, casillas, selectores,
listas, opción automática y clave técnica en detalle. Se conserva el contenido
principal de fondo. Los engranajes de launchers usan su catálogo autorizado.
El ámbito proyecto conserva el guardado individual por ajuste mediante los
servicios VLF existentes. El programa usa un lote validado antes de mutar.

`describe_settings` añade metadatos de formulario al payload existente:
control, anulabilidad y opciones del esquema. Los modos de guardado se toman
del registro, incluidos plugins; los temas proceden del servicio de apariencia.
Se conservan los métodos de guardado anteriores. El nuevo RPC de lote usa
`save_program_changes`, con la política por interfaz/launcher y la transacción
de acceso remoto existente. El formulario captura el contexto de proyecto y
lo pasa al sobre RPC, rechazando cambios de contexto entre ventanas.

Validación con configuración y VLF temporales:

- Igualdad de controles representados con todos los paths del catálogo,
  descontando solo el alias compuesto que duplica los controles de acceso.
- Guardado de varias preferencias; error en una sin escritura parcial;
  denegación de rutas internas, preferencias de CLI y launcher incorrecto.
- Búsqueda entre categorías manteniendo borradores; cancelar el descarte;
  confirmar el descarte; conservación del borrador tras error de validación.
- Selector de carpeta simulado: actualiza el borrador; configuración sin cambios
  hasta el guardado. Se reutiliza el selector nativo existente.
- Proyecto: cobertura completa, controles numéricos/anulables, guardado del
  nombre y rechazo de una edición después de activar otro proyecto.
- Ventanas de 1100×850, 560×500 y 390×650; footer visible y sin desborde horizontal.
- Capturas inspeccionadas de General, LANIP y formato estrecho.
- Suite de servicios relacionada: 122 correctas, 7 omitidas. Pruebas de navegador
  de esta ventana y regresiones anteriores: 6 correctas; ampliación del selector
  comprobada adicionalmente. Smoke Qt de páginas reales: 6 launchers correctos.

Se actualizan catálogo de errores y manual GUI. Sin cambios de parsers, versión
ni publicación. Los checks finales de referencias CLI/web son correctos en
el estado actual del checkout. La verificación manual de la ventana en Windows y la
extensión visual a los Settings propios de otras aplicaciones siguen pendientes.

## P103 y P94 · Sincronización LANIP y Settings LANCTL/GUI — 27/10/2026

P103: se reproduce en la página real de LANIP con servicios reales y dos VLF
provisionales: la carga inicial selecciona bien el primer proyecto, pero un
cambio desde LANCTL queda sin reflejar si no se entrega desktopDataChanged.
Antes, desktop.js solo consultaba sync_project bajo esa señal; launcher.js ya
contaba con un refresco de respaldo. No se afirma que la ausencia de señal sea
la única causa posible del informe original.

Se añade project_selection, RPC de lectura de la identidad vigente, sin exigir
el contexto antiguo ni leer inventario. LANIP comprueba la selección cada cinco
segundos cuando está libre y solicita actualización al recuperar el foco.
Nombre, contexto e inventario se aplican juntos desde sync_project. No se
solapan consultas, no se inicia la comprobación antes de cargar el inventario,
y se retiene la notificación si aparecen edición, modal, operación o cambio de
vista mientras llega la respuesta. Las guardas de escritura siguen intactas.

P94: se verifica y completa la integración ya existente del prototipo aprobado
como modal de LANCTL. Catálogo real completo, programa/proyecto, engranajes por
launcher, controles tipados y guardado real conservados. Se completan descripción
accesible, foco en búsqueda, estado ocupado, aviso de búsqueda vacía y foco
visible para pestañas/textarea/detalles. El mensaje de error usa el color de
texto del tema con un borde de error, evitando el rojo pálido sobre fondo claro.

Comprobaciones específicas:

- tests/test_lanip_project_sync_browser.py: cuatro casos correctos con servicios
  reales, ausencia de señal y protección de edición, modal y escaneo simulado.
  Al liberar el bloqueo se ve el segundo proyecto con su inventario, sin datos
  del primero ni sobrescritura del borrador.
- tests/test_settings_window_browser.py: tres casos correctos, incluido catálogo
  completo, guardado/cancelación, validación sin cambios parciales, proyecto
  obsoleto, foco, pestañas con flechas/Home/End y búsqueda sin resultados.
- Matriz visual: los cinco temas de GUI a 1100×850, 560×500 y 390×650, sin
  desbordamiento horizontal y con cierre/guardado visibles. Captura de tema
  claro inspeccionada en /tmp/lanctl-settings-light.png.
- Bloque conjunto de navegador con regresiones de alta manual, terminal e
  inventario: 12 pruebas correctas.
- tests/gui_project_bridge_smoke.py, Qt/pywebview offscreen con datos temporales:
  seis páginas reales correctas, cambios sin proyecto → primer VLF → segundo
  VLF en LANIP, contraste explícito con los otros cuatro launchers y apertura
  del modal de Settings con más de 50 controles reales. Avisos Qt de Vulkan y
  limpieza de perfiles y avisos de actividad por ausencia de una sesión GUI en
  el arnés; código de salida 0 y aserciones correctas.

Sin reconstrucción de instalables ni publicación. La certificación instalada
en Windows/Linux y las pantallas de Settings propias de otras aplicaciones
siguen pendientes; P94 se acredita aquí para LANCTL/GUI.

Cierre de validación de este encargo: integral final **1.621 pruebas y 1.008
subpruebas correctas, 90 omitidas, 21 deseleccionadas**, 86,95 s. La primera
integral tuvo un fallo al activar el proceso propietario de un plugin en
`test_worker_exits_when_owner_dies_even_without_windows_job`; el caso aislado
pasó en 0,63 s y la segunda integral completa pasó. No se ha determinado la
causa de esa intermitencia ni se ha modificado el runtime de plugins. La última
regresión de LANIP, tras añadir la guarda de carga inicial, vuelve a pasar sus
cuatro casos. Ruff/formato, catálogo de 1.629 puntos, referencias CLI/web,
higiene y comprobación del diff correctos.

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

Plan en `P100-ACTION-PLAN.md` y revisión desglosada en
`P100-PRELIMINARY-REVIEW.md`. Se implementan contrato v2 estructurado,
compatibilidad v1, validación estricta, fallback Python/frontend, protección de
claves técnicas históricas, catálogos inglés/español reproducibles y bindings
GUI explícitos con escape de contenido. La reexportación histórica
`settings_menu.CATEGORIES` se mantiene. La migración cubre partes de los seis
launchers, consolas, ayudas, TUI, GUI y ajustes, sin rediseño estético.

Catálogos: 745 claves por idioma, conjuntos y placeholders iguales. Auditoría
estática: 1.025 referencias explícitas, 601 claves distintas, ninguna referencia
reconocida ausente. CSV residual: 1.065 candidatos Python/HTML por clasificar;
contiene datos técnicos y no acredita exhaustividad de JavaScript dinámico.
P100 sigue abierta; no se declara completada la internacionalización integral.

Suite completa local, con `PYTHONPATH=src` para subprocesos de pruebas:
**1.667 pruebas y 1.008 subpruebas correctas**, 94 omitidas y 21 deseleccionadas,
90,48 s. Comprobaciones de catálogo de errores, catálogos/manifiesto, referencias
CLI/web, auditoría, Ruff, higiene y diff. La certificación nativa e instalables
Windows/Linux quedan pendientes. El informe de P100 recoge además la revisión
Chromium de bindings, datos, logs, seguridad de traducciones y flujos GUI.

## P100 — Continuación de migración y revisión local (27/10/2026)

- Catálogos oficiales inglés/español: 2.470 claves por idioma; sin diferencias de
  claves/parámetros ni consumidores explícitos inexistentes. 344 archivos auditados,
  2.893 referencias explícitas y 397 candidatos residuales con disposición revisada.
- Se amplían CLI/TUI/GUI, preguntas, ayudas avanzadas, informes y metadatos.
  Se conservan identificadores, datos y diagnósticos técnicos. Logs canónicos y
  navegación TUI independiente del idioma; carga diferida de diccionarios.
- Suite consolidada: 1.673 pruebas y 1.008 subpruebas superadas; 94 omitidas,
  21 deseleccionadas. Chromium final: 15 casos superados, incluidas cuatro variantes
  de sincronización de proyecto y cambio inglés/español sin modificar datos.
- El conjunto opcional antiguo que fija `channel="msedge"` no puede certificarse
  en este entorno sin Edge. Los fallos funcionales encontrados en el barrido
  (`returnwindow`, expectativa fija de idioma) se corrigieron y se verificaron.
- Ruff, generadores, higiene y diff comprobados. Dos archivos de completado
  preexistentes conservan diferencias de formato ajenas a esta modificación.
- Evidencia y límites: `P100-PRELIMINARY-REVIEW.md` y su JSON/CSV. P100 conserva
  pendientes estética, recorridos nativos completos y certificación de instaladores.


## Sincronización de experimental-gui — 30/10/2026

Se prepara la subida de los cambios locales de GUI, configuración, TUI,
localización, selección de proyecto, launchers y asistente Linux para
`0.3.4-alpha.2`. Se incluyen las fuentes y documentación; los instalables,
datos y configuración local quedan fuera de Git. `AGENTS.md` se conserva como
archivo local ignorado, conforme a la petición del usuario.

Ruff/formato, higiene, referencias CLI/web, catálogo de errores (1.663 puntos),
idiomas del instalador, versión y comprobación del diff correctos. Se actualizan
dos pruebas a la separación entre compilación/empaquetado Linux y al comando
del helper en ejecución desde fuentes. Los CSV P100 mantienen sus bytes y
finales de línea originales mediante atributos Git, para conservar sus hashes.

Suite general aislada: **1.687 pruebas correctas, 94 omitidas, 21 deseleccionadas
y 1.008 subpruebas correctas; una prueba falla**. La prueba pendiente es
`test_revocation_interrupts_callback_and_native_threads` de
`tests/test_plugin_process_runtime.py`: el proceso aislado devuelve
`RuntimeError: can't start new thread`. La repetición individual reproduce el
fallo; no se ha omitido la prueba ni relajado el aislamiento. Debe resolverse
antes de certificar la integración o una versión estable.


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

Código final: grupo monitor/checks/cancelación/admisión/SQLite/acceso/componente
instalador **85 passed (3,17 s)** en `/tmp/lanctl-p110-final-monitor.log`.
Adaptadores GUI sin navegador y scanner **19 passed, 1 skipped (1,07 s)** en
`/tmp/lanctl-p110-final-adapters.log`. La omisión corresponde al entorno nativo;
no se interpreta como prueba superada. Grupos ejecutados secuencialmente.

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

No se ejecuta navegador ni Qt nativo por la presión de memoria. P90 sigue
pendiente de su matriz nativa, P88/P103 mantienen su evidencia previa en fuentes.
Se confirma en código una carencia distinta: sin projectWorkspace,
workspace_is_dirty devuelve False, y la configuración sin VLF conserva almacenes
locales existentes. No hay todavía un entorno provisional explícito aislado ni
el diálogo de último propietario P99. Habilitar acciones o cambiar ese booleano
sin aislar almacenes podría confundir inventario histórico con modificaciones
nuevas. Próximo trabajo: contrato de entorno provisional compartido y guardado,
sin tocar datos reales ni reinterpretar configuración privada como datos VLF.

## P98/P99 — base explícita de entorno provisional (04/11, 02:25 Madrid)

Nuevo core/projects/provisional.py prepara un workspace UUID vacío e independiente
con red/grupos/físico, monitor y rutas privadas propias; devuelve configuración
de operación sin guardarla globalmente ni copiar inventario histórico. Metadata
versionada con fingerprint inicial compatible con detección existente de cambios.
Reapertura explícita comparte datos; documentos incompletos/versiones desconocidas
fallan sin reiniciar archivos. Se rechazan enlaces que salgan del directorio.

Tres regresiones iniciales: aislamiento/configuración base intacta, reapertura y
cambios pendientes, versión desconocida/archivo faltante sin recreación. Primer
resultado: 3 passed (0,07 s). Un mensaje bilingüe nuevo; 2.505 claves generadas,
catálogo regenerado (1.739 puntos), Ruff/formato correctos. No se activa aún en
GUI, por lo que no redirige datos del usuario ni se presenta como P98/P99 completo.
Faltan guardado/reapertura VLF y coordinación de selección, operaciones y último
propietario. Se preservan todos los cambios locales de otras tareas.

### P98/P99 — guardado verificable del provisional (04/11, 02:35 Madrid)

save_provisional_project guarda bajo locks una instantánea VLF sin dispositivos
reservados añadidos implícitamente. Verifica el archivo y lo materializa aparte,
comparando fingerprint de red/grupos/físico con el origen. Nunca cambia selección
ni marca limpio el provisional: permanece disponible ante cancelación/reintento.
Sobrescritura de destino prohibida. Credenciales y auditorías privadas se excluyen
explícitamente mediante rutas temporales vacías; no altera sus archivos originales.

Regresión de ida/vuelta con dispositivo manual sin MAC, grupo y switch físico,
vault centinela ausente del ZIP y conservado en origen; fallo con destino existente
conserva destino y datos. Los primeros intentos de prueba usaron capitalización
incorrecta de grupo/API de lectura física y después una inserción dejó tres líneas
en el test incorrecto: corregidos; no eran fallos funcionales del guardado.
Mensaje bilingüe de verificación; 2.506 claves y catálogo 1.740 puntos generados.
La integración con GUI, selección y cierre concurrente sigue pendiente; no se
activa automáticamente este servicio ni se considera cerrada P98/P99.
Resultado final del grupo provisional/workspace/físico: **27 passed,
1 deselected (1,50 s)** en `/tmp/lanctl-provisional-save-tests.log`.
Ruff, formato, higiene y diff correctos; auditoría e idiomas comprobados.

### P98/P99 — propietarios y reserva de cierre (04/11, 02:45 Madrid)

El servicio provisional registra propietarios por ID de sesión viva del
coordinador, vinculado al principal real del SO. Una reserva con token exclusivo
serializa cierres y conserva al propietario hasta confirmar cierre nativo. Otras
incorporaciones y escrituras que usan provisional_operation quedan bloqueadas;
cancelar con el token correcto restaura el trabajo, sin borrar datos. Se depuran
referencias a sesiones muertas; la consulta se hace bajo lock de metadata.

Regresiones: cierre intermedio con datos y cancelación, token obsoleto rechazado,
dos solicitudes concurrentes con un único ganador, propietario desconocido y
último propietario tras retirar peer. Se corrigió el nombre del método de cierre
del coordinador en una prueba inicial. Mensaje bilingüe nuevo (2.507 claves).
Protocolo parcial: falta finalización del cierre y conexión GUI; no bloquea
escrituras antiguas que aún no pasan por este adaptador. P98/P99 abiertas.

### P98/P99 — decisión y confirmación del cierre (04/11, 02:55 Madrid)

Servicio de cierre en dos fases: preparar decisión sin liberar dueño y confirmar
tras cierre nativo correcto. Intermedios conservan cambios compartidos; último
con cambios exige guardar o descartar. Guardado se ejecuta fuera del lock simple
de metadata, evitando invertir el orden del conjunto de locks de almacenamiento;
la reserva bloquea escrituras cooperativas mientras tanto. Guarda fingerprint
del VLF verificado y lo compara antes de confirmar. Fallo deja propietario/datos
y permite cancelar. Descarte marca el entorno cerrado, sin borrar archivos ajenos
ni destruir el origen recuperable. Incorporarse a un entorno cerrado se rechaza.

Pruebas: dos propietarios, cierre intermedio sin pregunta, último con decisión,
guardado y descarte, rechazo de confirmación prematura, fallo de destino existente
y continuación tras cancelar. P98/P99 continúan abiertas: estas APIs no están
conectadas aún a las ventanas ni a su selector de destino. No se representa una
simulación de cierre nativo como certificación de Qt ni de Windows.
Grupo provisional/propietarios: **11 passed (0,25 s)** en
`/tmp/lanctl-provisional-close.log`; Ruff/formato, catálogo generado (1.752 puntos),
auditoría e higiene comprobados, diff correcto. Sin navegador ni suite general.

### P98/P99 — validación del protocolo antes de activarlo (04/11, 03:05)

Se rechazan schemaVersion desconocida, principal ajeno y tipos inválidos del
registro de propietarios antes de escribir metadata. Tres regresiones conservan
el documento inválido byte a byte. No se migra ni se reinicia corrupción.

La activación automática GUI queda intencionadamente sin conectar mientras falten
una selección compartida por usuario, protección del cambio a VLF y el recorrido
nativo de cierre/selector. Activarla ahora redirigiría almacenes antes de tener
ese recorrido completo. La integración necesita tratar la reconciliación de
Session, PROJECT_KEYS y los tres cierres JS existentes de forma conjunta; un
simple booleano dirty o un cambio global de rutas no cumple P98/P99. Se mantienen
las pruebas nativas aplazadas por memoria y se permite avanzar en bloques
independientes del instalador sin presentar el provisional como terminado.
Grupo provisional final: **14 passed (0,29 s)** en
`/tmp/lanctl-provisional-guards.log`; Ruff/formato, catálogo (1.752 puntos), higiene
y diff correctos. P98/P99 siguen abiertas y sin cambios automáticos de rutas.

## P71.4 — respuesta de cuenta preliminar y canales de proceso (04/11, 03:15)

Se detecta una causa de falso fallo en el instalador Linux: QProcess fusionaba
stderr con stdout, pero command_finished exigía JSON puro para confirmar la
cuenta. Un diagnóstico de pkexec/Qt podía invalidar una respuesta de creación
correcta. Se separan canales, se drena stderr y se descarta para el helper de
cuenta, sin copiar contenido potencialmente privado al log. Los demás pasos
conservan stderr visible en su registro. JSON inválido sigue siendo fallo.

Regresión con QProcess real y Qt widgets offscreen, stderr centinela y stdout
JSON de éxito; confirma finalización y ausencia del centinela en el log. Grupo
inicial cuenta/envío por stdin/autenticación existente: **3 passed, 8 deselected
(0,45 s)**. No se usa navegador, WebEngine, elevación ni instalación real.
Ruff/formato correctos y catálogo regenerado (1.752 puntos). P71 sigue abierta;
no demuestra que éste sea el fallo del portátil ni certifica el instalable.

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

Recorrido Qt offscreen normal/avanzado hasta revisión, cuenta omitida/presente,
plan efectivo y limpieza de secretos; con idiomas: **26 passed (1,45 s)**,
`/tmp/lanctl-installer-advanced.log`. Ruff/formato, catálogo (1.752 puntos), higiene
y diff correctos. P71 sigue parcial: no completa las cinco páginas Windows,
listeners SSH/HTTPS ni la certificación del instalable. No elevación real ni
navegadores; solo widgets Qt de pruebas temporales.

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

Regresión de archivo ajeno conservado, instalación nueva, actualización propia
y edición de usuario conservada. Se mantienen pruebas Qt Linux y selección de
completado. No se ejecuta desinstalación ni se considera P72 cerrada; continúa
pendiente la ejecución segura multiplataforma y el resto de recursos/datos.
También se corrige la deselección de completado: conservar el encabezado LANCTL
ya no autoriza a borrar una versión editada por el usuario. Solo se retira el
archivo registrado cuyo hash sigue intacto. Regresión específica con el encabezado
y cambios añadidos. Resultado final: **18 passed (grupo instalador/inventario)**,
registro `/tmp/lanctl-installer-preserve-files.log`; Ruff/formato, 2.510 claves,
catálogo (1.757 puntos), higiene y diff comprobados.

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

Causa concreta en fuentes: GuiInstance detectaba el segundo arranque y enviaba
solo `view=gui`; se perdían LANCTL_GUI_VIEW y LANCTL_GUI_SOURCE_SESSION. Ahora
forwardea vista/origen por un comando local monitor-view validado para destino
LANMON GUI vivo y origen del mismo principal. No admite comandos de shell ni
payload de reporte; conserva la autorización de foco Windows existente.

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

Dos regresiones: origen LANIP/proyecto A, monitor mostrando proyecto B, con/sin
501 registros posteriores de otra sesión. Comprueban error/origen original,
launcher y proyecto del reporte y catálogo de sesiones conservado. Con soporte
GUI: **15 passed, 6 skipped (grupo)** en `/tmp/lanctl-monitor-report-context.log`.
Ruff/formato y catálogo regenerado. P97 sigue abierta para visualización de
borradores, foco nativo y origen que desaparezca antes de recibir la solicitud.
No se inicia navegador ni se publica reporte; todos los proyectos son temporales.

## P113 — validadores fuera de las interfaces (04/11, 04:25 Madrid)

Se extrae layout puro a shared/tui_layout.py y preferencias de teclas/footer a
shared/tui_keyboard.py. settings_policy/catalog importan esas capas compartidas.
Los módulos históricos LANIP TUI reexportan los mismos objetos; decodificación
Windows/POSIX, terminal y etiquetas propias permanecen en su adaptador. Se
conservan firmas, formatos, constantes y comportamiento de validación.

Pruebas: alias históricos; auditoría AST de todos los imports directos Core y
los contratos compartidos; proceso frío con MetaPathFinder que prohíbe imports
de interfaces y valida layout/teclas/duplicados. Primer test pasó un porcentaje
string al catálogo tipado, que ya requería int: corregida la entrada del test,
sin relajar el validador. Contratos/TUI/preferencias: **151 passed, 379 subtests
passed (4,36 s)** en `/tmp/lanctl-p113-contracts.log`. Settings CLI/política/GUI:
**76 passed (0,92 s)** en `/tmp/lanctl-p113-settings.log`.

Ruff y formato (7 archivos), catálogo generado (1.760 puntos), auditoría de idiomas
regenerada/comprobada, referencias CLI/web, higiene y diff correctos. No nuevos
textos ni cambios de traducción: literales preexistentes conservados, P100 mantiene
su alcance. No se repite suite general ni navegador por memoria.

Excepción transitoria explícita: settings_catalog.set_program_value sigue siendo
un adaptador compatible al servicio apps.suite.settings; no importa una interfaz
TUI/GUI. P113 no exige reescribir todos los servicios del Core. La prueba AST
comprueba imports directos; el proceso frío comprueba el recorrido de validación
seleccionado, sin afirmar cubrir todo import dinámico posible. P113 corregida en
fuentes; compilación/certificación multiplataforma siguen en P115/P32.

## P115 — validación amplia con memoria acotada por proceso (04/11, 04:35)

Para evitar otra suite monolítica bajo presión de RAM se inicia una pasada de
los 162 archivos test_*.py, cada uno en un pytest separado y en serie. Respeta
el filtro normal not legacy_gui. Salidas por archivo y estado recuperable en
`/tmp/lanctl-group-validation/`. El supervisor detiene solo sus procesos si
MemAvailable baja de 500 MiB durante una prueba (650 MiB antes de iniciar otra),
si un archivo supera 90 s o si el bloque supera 15 min. No relaja límites de
plugins ni inicia navegadores opt-in. La pasada aún no se declara completada.

Primer fallo, con fuentes inmóviles: test_gui_window_icons simulaba sys.platform
Darwin antes de una importación perezosa de urllib; un archivo frío intentaba
cargar _scproxy en Linux. El conjunto anterior lo ocultaba por caché de imports.
Se inicializa urllib con la plataforma nativa antes de simular el destino del
icono, conservando todas las aserciones. Archivo aislado corregido: **12 passed,
12 skipped (0,18 s)** en `/tmp/lanctl-gui-window-icons-cold.log`. No es evidencia
de un fallo de LANCTL en macOS (plataforma no soportada) ni cambia producción.
Fallo original conservado como `test_gui_window_icons.first-failure.log` y
`state-first-failure.json`; se reanuda desde ese archivo, sin repetir los grupos
anteriores. La corrección afecta solo al test; resultados de ambos bloques se
identificarán como validación dividida, no una suite única en el mismo proceso.

Controles globales previos: Ruff correcto, **601 archivos** con formato conforme,
idiomas (2.513 claves), manifiesto, auditoría, catálogo (1.760 puntos), referencias
CLI/web, higiene, diff y pip check correctos. Sintaxis Node de todos los JS GUI
correcta. Durante cada bloque no se modifica código de aplicación ni pruebas.

### P115 — resultado de validación dividida (04/11, 04:45 Madrid)

Completados los **162 archivos**: **1.854 passed, 96 skipped, 21 deselected y
1.008 subtests passed**. Cero avisos en los resúmenes y sin patrones de warnings,
excepciones de hilo o resource_tracker en los logs finales. El único código 5
corresponde a test_gui.py: sus 20 casos legacy_gui están deseleccionados por la
política normal; no es un archivo con fallo oculto. El otro caso deseleccionado
figura en su archivo. No hubo parada por el supervisor de memoria/tiempo.

Primero se completaron 43 archivos; el test frío de iconos se corrigió como se
detalla arriba y se reanudaron los restantes. No se modificó producción entre
ambos bloques. El último bloque tardó **115,99 s**, con fuentes de aplicación,
pruebas, JS y asistente Linux inmóviles durante su ejecución. SHA-256 del conjunto
final: `ac6bf12fca20525cf437d4a061e61a2fed84b9eeee4a9dbbbd5e34d158becc2d`.
Resultados detallados: `/tmp/lanctl-group-validation/state.json` y
`/tmp/lanctl-group-validation/aggregate.json`; logs separados en ese directorio.

Esta evidencia valida todos los archivos seleccionados en procesos aislados;
**no sustituye una suite monolítica para detectar contaminación de estado entre
archivos** ni certifica Windows, instalables, foco GUI nativo o carga prolongada.
P114 sigue abierta por su causa intermitente original; P115/P32 conservan sus
pendientes. La RAM global no se fuerza a agotarse y no se relajan límites del
runtime. Solo se detienen/recogen procesos propios de prueba.

### P97 — reutilización directa y fallo visible (04/11, 04:55 Madrid)

open_monitor reutiliza una sesión LANMON GUI preparada del mismo coordinador:
espera su acuse con focus_gui y no crea un proceso duplicado. Si el receptor
rechaza/falla, la GUI de origen recibe diagnóstico con errorId. La ruta de
arranque sigue disponible si no hay instancia preparada, conservando el forward
ante la carrera de dos arranques. El mensaje ahora indica petición enviada,
sin afirmar visibilidad/foco que el gestor de ventanas no haya certificado.

Dos regresiones con sesiones reales y Popen prohibido: recepción correcta y
fallo sintético del receptor expuesto al llamador. Con soporte GUI: **17 passed,
6 skipped (3,85 s)** en `/tmp/lanctl-monitor-ready-reuse.log`. Ruff/formato,
idiomas (2.514 claves), catálogo (1.760 puntos), auditoría e higiene comprobados.
Estos cambios son posteriores a la pasada dividida de 162 archivos; se verifican
con el grupo afectado y no se presentan como parte de aquella instantánea.
P97 sigue abierta para recorrido visual/foco nativo y conservación de borradores
comprobada en navegador. Sin proceso GUI adicional ni navegador en estas pruebas.

### P97 — cola frontend y borrador, sin navegador (04/11, 05:05 Madrid)

Un adaptador DOM ligero ejecuta el script real monitor-support.js en Node. Al
revisar simultaneidad se detecta que dos listeners async podían decidir abrir
antes de recibir actividad y mezclar el origen. Se serializan las peticiones en
una Promise queue y se utiliza también para la vista inicial, eliminando el timer
de sondeo extra de arranque. El input invalida avisos/preview obsoletos.

Comprobados arranque con sesión inicial, dos peticiones concurrentes conservando
el primer origen, borrador cerrado que se reabre sin sobrescribir texto/origen,
aviso de conservación, foco de campo y rechazo de vista arbitraria. El test no
usa un browser ni demuestra layout, APIs nativas o permisos de foco. El wrapper
pytest usa Node disponible o LANCTL_NODE_EXECUTABLE y es opcional sin Node.
Grupo con Node habilitado: **18 passed, 6 skipped (grupo)**,
`/tmp/lanctl-monitor-view-frontend.log`. Las seis omisiones son comprobaciones
nativas existentes; el comportamiento Node sí se ejecuta. P97 permanece abierta.
No nuevos recursos de texto ni cambios de contrato/IDs; sintaxis JS, Ruff y diff
correctos. La prueba no sustituye el recorrido de Linux/Windows minimizado/detrás.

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

La nueva pasada completa tras la mitigación de allocator termina correctamente:
**162 archivos, 1.864 passed, 96 skipped, 21 deselected y 1.008 subtests passed**.
Cero avisos y sin patrones de excepción de hilo/resource_tracker en los logs.
El único exit 5 es test_gui.py con 20 legacy_gui deseleccionados explícitamente.
Node habilitado para P97; los tests de navegador/nativos opt-in siguen omitidos.

Duración **153,49 s**, con fuentes inmóviles de principio a fin. Huella SHA-256
(código, tests Python/CJS, JS GUI y asistente Linux):
`9ce08d8f29ee4be0419ec767513909e2614d0a683a376492f66a4cce285a5270`.
Estado y agregado: `/tmp/lanctl-final-allocator-validation/state.json` y
`/tmp/lanctl-final-allocator-validation/aggregate.json`; logs separados allí.
El fallo anterior de la otra instantánea permanece conservado y documentado,
no se reemplaza ni se trata como una pasada correcta.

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

Cerradas en fuentes en esta tanda: **P110, P112 y P113**. Avances parciales:
P98/P99 (servicio provisional sin activación GUI), P71/P72 (instalador Linux,
cuenta y conservación/inventario de archivos), P97 (entrega, cola y borradores,
sin certificación de foco nativo), P114 (limpieza y mitigación de reserva virtual,
causa aún abierta). P115/P32 mantienen Windows, instalables y validación nativa.
Quedan 36 entradas abiertas: 32 P, 3 REF y una revisión visual.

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
de GUI no instalada coordinada con P117 y certificación nativa Windows/Linux.
No se generan instaladores. Idiomas y referencias CLI/web regenerados; catálogo
de errores regenerado por desplazamiento de líneas, sin nuevos IDs ni puntos.

Controles finales del bloque: Ruff y formato de los cuatro Python afectados,
2514 claves por idioma, referencias CLI/web, catálogo de 1765 puntos, higiene
y `git diff --check` correctos. Casos adicionales verifican argv del ejecutable,
reutilización de GUI existente y fallo de lectura de configuración con su origen.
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
- `.venv/bin/python -m pytest -q tests/test_shortcuts.py`: **38 passed**.
  Matriz seis launchers × tres modos, validaciones, GUI ausente declarada por
  llamador, ejecutable ausente, colisiones, fallo de publicación y temporales.
  `desktop-file-validate` pasó. Gio abrió un ejecutable temporal inofensivo y
  confirmó argv y cwd con espacios, Unicode, comillas, `$` y acentos graves.
- Hallazgo: Gio rechaza ejecutables con `%` incluso con escape `%%` aceptado
  por el validador; el servicio rechaza estas rutas expresamente. No se ocultó
  el fallo ni se declaró compatibilidad. `=` también se rechaza según norma.
- Limitaciones: no es una herramienta de usuario aún. Faltan integración de
  interfaz, Windows, disponibilidad GUI real, resolución de distribución,
  reemplazo/reparación y confianza del escritorio. No se adaptó todavía el
  instalador; no se generaron ni certificaron binarios. Las pruebas nativas
  usan un grabador temporal, no abren ventanas LANCTL reales.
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
- Distribución compilada: `application_directory()` usa ejecutable real. Desde
  fuentes exige carpeta explícita; no usa Python ni cwd como destino implícito.
  GUI ausente detectada por módulo `webview`; pendiente inventario P117 y
  comprobación de todos los runtimes gráficos nativos. Windows se rechaza.
- Nuevas ayudas, resultado y error general en fuente bilingüe; excepción
  conservada con origen `LANCTL.Suite.Shortcut.Create`. Recursos y referencias
  CLI/web regenerados, Clink actualizado. Sin cambios de IDs públicos del Core.
- `.venv/bin/python -m pytest -q tests/test_shortcuts_cli.py
  tests/test_shortcuts.py tests/test_clink.py`: **55 passed, 6 subtests passed**.
  Incluye despacho real del parser raíz, vista previa, creación, colisión,
  ausencia de GUI, fuentes sin distribución, ruta compilada y plataforma ajena.
- Ruff y formato correctos. Catálogo de errores regenerado/verificado: 1778
  puntos. Catálogos de idioma (2526 claves por idioma), recursos de instalador,
  auditoría de idiomas, referencias e higiene comprobados. Se regeneró la
  auditoría al quedar obsoleta por los nuevos consumidores y números de línea.
- Sin build, instalación, publicación ni pruebas amplias por presión de memoria.
  Permanecen pendientes pantalla GUI/TUI, Windows, reparación, reemplazo
  confirmado e integración/certificación de instalables. P118 continúa abierta.


## P92 — propuesta escrita de iconos por tema (04/11/2026)

Trabajo documental de bajo consumo en `codex/p92-icon-theme-proposal`.
Se conservaron todos los cambios locales preexistentes, incluidos P118 y sus
recursos de idioma. Sin cambios operativos, de recursos gráficos o de datos.

- Revisados SVG LANCTL/LANIP, presets GUI, aplicación/cancelación de tokens,
  CSS de tarjetas, favicons, puntos de entrada, adaptador Windows, spec e Inno.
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

## P118 — formulario GUI Linux y confirmación (04/11/2026)

- Se revisaron backlog y reglas actualizados; se conservaron P121 y documentos
  nuevos de otros trabajos, sin reinterpretarlos como autorización de migración.
- `ShortcutGuiMixin` expone opciones, selección nativa de carpetas/icono, vista
  previa y creación mediante el servicio compartido. `SuiteApi` hereda el mixin;
  RPC bajo su frontera existente de errores y bloqueo. Mensaje visible traducido
  con errorId/errorDetails originales conservados. Sin proyecto requerido.
- `suite-shortcuts.js` y acción de barra abren formulario con aplicación, modo,
  nombre y rutas. Opciones GUI ausente filtradas por disponibilidad declarada.
  Vista previa con ejecutable, argumentos, directorio de trabajo, icono y archivo;
  confirmación local mediante diálogo existente. Contenido insertado con
  textContent, sin interpretar rutas o nombres como HTML. Campos y botones
  traducidos en inglés/español; foco inicial en nombre y cancelación del diálogo.
- Un único token por API, validado y consumido antes de escribir. Nueva vista
  previa invalida la anterior, incluso si la validación falla. No sobrescribe
  archivos ni enlaces; reintentar necesita nueva vista previa. Cerrar/cancelar
  sin confirmar no escribe. El token no se persiste.
- Pruebas ligeras: servicio/CLI/GUI **63 passed**; suite GUI existente **22
  passed**. Incluyen RPC SuiteApi real sin proyecto, diagnóstico original,
  datos inválidos, GUI ausente, colisiones, token anterior/reutilizado y selector
  cancelado. Formulario ejecutado en Node con DOM simulado: selección, selector
  cancelado, vista previa, confirmación y formulario cerrado durante espera.
  Comprobación de sintaxis Node para `suite.js` y `suite-shortcuts.js` correcta.
- Se preservaron fuentes y recursos añadidos previamente; LANCTL.spec empaqueta
  el directorio gui completo, incluido el archivo nuevo. No hay build real.
- Pendientes: revisión visual, atajos y lector de pantalla en ventana nativa,
  terminales reales, componente/inventario P117, Windows, reemplazo/reparación,
  portables/instalados y certificación. No se abrió navegador por RAM disponible
  inicial ~400 MB y swap llena. No se afirma certificación de GUI por el DOM.
- Controles finales: Ruff/formato y `git diff --check` correctos; catálogos
  inglés/español con 2536 claves, recursos de instalador y auditoría de idiomas
  comprobados; errorList regenerado/verificado (1784 puntos), referencias CLI/web
  e higiene correctas. Sin commits, push, releases ni procesos propios pendientes.

## P118 — adaptador Windows en fuentes (04/11/2026)

- Se mantiene alcance P118, backlog actualizado y trabajo ajeno conservado.
  `core/shortcuts_windows.py` planifica destinos Shell Link nativos: consola
  `.exe` para CLI/TUI; `lanctl-window.exe` para GUI, conforme al host existente.
  Ejecutable, argumentos, cwd, nombre e icono separados. Nombres reservados,
  rutas de entorno ambiguas y ejecutables/host/iconos ausentes se rechazan.
- WScript.Shell mediante Windows PowerShell del sistema (sin búsqueda en cwd o
  PATH), script fijo y JSON ASCII por stdin. Sin interpolación de rutas en código
  ni elevación. Referencia del mecanismo:
  https://learn.microsoft.com/en-us/troubleshoot/windows-client/admin-development/create-desktop-shortcut-with-wsh
- COM guarda en carpeta temporal del destino. Readback verifica destino,
  argumentos y cwd; solo después se publica mediante rename Windows, que rechaza
  destinos existentes. Fallos de permisos, proceso, timeout o ausencia de salida
  conservan su excepción; no publican un archivo parcial y limpian temporales.
- Despacho compartido `plan_shortcut/create_shortcut` conectado a CLI y GUI.
  Se actualizan ayudas y textos para ambas plataformas, preservando sus claves.
- `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q
  tests/test_shortcuts_windows.py`: **39 passed, 1 skipped**. Matriz 6×3 de
  planificación, iconos/cwd/destino, nombres inválidos, transporte JSON separado
  del script, limpieza ante error/timeout y colisión sin invocar PowerShell.
  La prueba omitida ejecuta COM y verifica un link real únicamente en Windows.
- Las 39 pruebas locales usan ejecutables y Shell Link simulados; no demuestran
  que COM, PowerShell, consola o GUI funcionen en una instalación Windows real.
  P118 permanece parcial; sustitución, reparación y certificación pendientes.
- Presión de memoria: RAM disponible bajó de 415 MB a 96 MB, swap llena. Se
  desactivó únicamente la carga automática de plugins pytest para estas pruebas
  de stdlib. No se abrió navegador ni se compiló; la validación amplia de los
  adaptadores CLI/GUI modificados queda pendiente por recursos. No se cancelaron
  ni cerraron procesos ajenos para ganar memoria.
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
- RAM inicial 218 MiB disponibles, swap llena; cuota Codex aplicable restante
  98 %. Comprobación secuencial, plugins pytest automáticos desactivados y
  `ulimit -v 196608` (192 MiB de espacio virtual):
  `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q
  tests/test_shortcuts.py tests/test_shortcuts_cli.py tests/test_shortcuts_gui.py`.
  Resultado: **61 passed, 2 failed, 100.76 s**.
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

- Revisión actual de `GuiSupportMixin.project_call` y del generador instalado
  de pywebview: los parámetros posicionales exportados son expected, method y
  action_arguments. El alias Python arguments sigue siendo keyword-only. La
  fuente de pywebview genera funciones JS que serializan el objeto arguments;
  conservar el cambio evita sombrearlo. Esta lectura estática no prueba el
  envío de una llamada nativa ni la matriz funcional completa.
- El smoke Qt existente abría seis ventanas de una vez. Se añade `--launcher`
  con las seis opciones para construir y abrir solo la API/ventana elegida;
  omitirlo conserva el comportamiento anterior de seis ventanas y P88/P103.
  Los recursos y directorio de datos siguen siendo temporales, sin escaneo real.
- El JSON de resultado diferencia `crossWindowChecked`, `settingsChecked`,
  `scanChecked` y `closeDecisionsChecked`. Las dos últimas son False: el smoke
  no comprueba esos recorridos y no debe presentarse como cierre total de P90.
- `python tests/gui_project_bridge_smoke.py --help`: salida 0 y seis opciones.
  `--launcher invalid`: salida 2 antes de crear datos o importar Qt/webview.
  Ambas comprobaciones se ejecutaron con límite virtual 64 MiB, exclusivamente
  sobre el parser stdlib; no se aplica ese límite a Qt/Node. Ruff y formato
  correctos. Sin prueba nativa: RAM disponible inicial 127 MiB, swap llena.
- Idiomas/referencias de producto/catálogo de errores: no aplica al cambio;
  solo se modifica un script opt-in de pruebas, no los comandos distribuidos,
  mensajes de aplicación, contratos o puntos de error del código de producto.
  No se regeneran catálogos que no han cambiado ni se certifica GUI.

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

P90/P88 permanecen abiertas. No se lanzaron navegadores, Qt, builds o nuevas
suites pesadas. Sin cambios sobre procesos ajenos, instalaciones o datos reales.

## Revisión de estado y revalidación dirigida — 05/11/2026

Árbol limpio al inicio; rama y fuentes conservadas. Se revisaron las reglas,
backlog, código y evidencias antes de actualizar estados. La cuota aplicable
Codex tenía 97 % restante; RAM disponible inicial ~2986 MiB y swap vacía,
frente a la presión documentada del 04/11. Todas las ejecuciones fueron
secuenciales, con datos temporales, sin escaneo de red ni modificaciones sobre
instalaciones, proyectos o procesos del usuario.

1. **P118:** `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q
   tests/test_shortcuts.py tests/test_shortcuts_cli.py tests/test_shortcuts_gui.py
   tests/test_shortcuts_windows.py`: **102 passed, 1 skipped, 1.06 s**. No se
   hereda el límite virtual erróneo de la pasada anterior. Gio y Node pasan;
   la única omisión es COM nativo Windows. Supera los dos fallos de aquella
   selección; no certifica artefactos ni Windows.
2. **P90/P88/P103:** `QT_QPA_PLATFORM=offscreen
   QTWEBENGINE_DISABLE_SANDBOX=1 .venv/bin/python tests/gui_project_bridge_smoke.py
   --launcher LANZADOR`, repetido por separado para lanip, lanctl, lanwire,
   lanrack, lanaccess y lanmon. Las seis ejecuciones terminan con código 0 y
   passed=[lanzador]. Comprueban página real, RPC project_state, contexto obsoleto
   y destino privado rechazados; LANCTL también abre Settings. Qt offscreen no
   equivale a revisión visual humana.
3. **Conjunto Qt:** mismo script sin --launcher, código 0; passed contiene los
   seis launchers, crossWindowChecked=true y settingsChecked=true. Cambios entre
   dos VLF temporales convergen entre ventanas. scanChecked=false y
   closeDecisionsChecked=false: no completa esos criterios de P90/P98/P99.
   El arnés no registra sesiones GUI reales y no certifica notificaciones de
   agentes, entrega de actividad a LANMON ni cierre confirmado de propietarios.
   Se acotó cada proceso por timeout (75 s individual, 90 s conjunto), sin
   alcanzarlo. pywebview 6.2.1, PyQt6 6.11.0, PyQt6-WebEngine 6.11.0.
4. **Observaciones del arnés:** advertencias Vulkan/offscreen y actividad sin
   sesión GUI; al apagar el conjunto aparece `Release of profile requested but
   WebEnginePage still not deleted. Expect troubles !`. Se conserva como
   observación P115 pendiente de clasificar; no atribuir una causa de producto
   ni afirmar que el ciclo completo de destrucción está certificado.
5. **P98/P99/P122:** `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m
   pytest -q tests/test_provisional_workspace.py tests/test_provisional_owners.py
   tests/test_tui_posix_navigation.py`: **22 passed, 1.24 s**. La lectura de
   `core/projects/provisional.py` confirma preparación, guardado y cierre por
   dueño en servicios. Búsqueda de sus funciones de ciclo en apps/bootstrap
   sin llamadas: falta la integración GUI, coherente con el criterio original.
   La prueba PTY no valida el binario instalado del usuario.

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

- Se amplió `tests/gui_project_bridge_smoke.py` con --close-decision y un VLF
  temporal con un elemento manual pendiente. Se enlaza cada API con su ventana
  como en el host real, se pulsa la decisión real del formulario y se comprueba
  closed, reapertura y conservación de datos. La ejecución es offscreen, sin
  sondeos de red ni proyectos reales.
- La primera comparación de todo el ZIP falló porque HistoryWriter añade
  eventos a logs/ y actualiza updated/contentHash/checksum aunque el inventario
  siga sin guardar. Se inspeccionaron las diferencias antes de ajustar la prueba:
  ahora conserva toda la comparación de datos y metadatos estables, permitiendo
  únicamente historial y sus hashes/fecha. No se eliminó la validación de datos.
- Guardar y descartar podían cerrar la ventana y conservar correctamente los
  datos, pero dejaban vivo un hilo no daemon. Timeouts propios acotaron las
  reproducciones (90 s inicialmente, 25 s al confirmar); el resultado completo
  fue fallo/124, no un pase por imprimir un JSON temprano.
- Stack del hilo: pywebview util.py:_call → Window.evaluate_js → qt.evaluate_js
  → Semaphore.acquire. La respuesta RPC intenta volver a una ventana destruida.
  pywebview 6.2.1 y PyQt6/WebEngine 6.11.0. El arnés también tenía una carrera
  al borrar temporales antes de que terminara su verificador tras closed: ahora
  espera verified y detiene su manager de plugins antes de retirar datos.

### Cambio final

- Nuevo adaptador GUI `native_close.py`: ticket opaco de un solo uso, canal de
  estado público de pywebview sin respuesta RPC, espera acotada del hilo exacto
  de preparación, revalidación de proyecto y llamada al cierre existente.
  Se utiliza el mismo servicio de guardado/descarte; no se duplican sus reglas.
- Nuevo RPC aditivo prepare_native_close incluido en la lista permitida de
  acciones con contexto. No se renombra request_close ni ningún ID público.
  Las GUI cargan native-close.js y pasan por él; los clientes de prueba/legados
  sin canal de estado conservan la llamada anterior y sus argumentos.
- Errores traducidos en español/inglés y diagnóstico original preservado en
  el estado de error. Tokens/contexto/hilos no se guardan en configuración ni
  VLF. Un contexto obsoleto, ticket ajeno/reutilizado, hilo no confirmado o
  guardado fallido no cierra la ventana. Reintento con preparación nueva.
- Los cuatro launchers especializados restauran _closing si destroy falla;
  regresión parametrizada confirma error con origen y reintento correcto.

### Evidencia final

- `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q
  tests/test_native_close.py tests/test_desktop_gui.py tests/test_suite_gui.py
  tests/test_project_sync.py tests/test_launcher_gui.py
  tests/test_http_session_headers.py`:
  **97 passed, 2 skipped**. Las dos omisiones son pruebas de navegador
  opcionales, no fallos ocultados. Incluye Node para el recibo, errores/reintento
  y preservación de argumentos legados; Python para tickets, espera, contexto,
  errores originales y cierre no confirmado, además de regresiones existentes.
- Qt real, secuencial, con límite externo de proceso/grupo de 45 s:
  `QT_QPA_PLATFORM=offscreen QTWEBENGINE_DISABLE_SANDBOX=1 .venv/bin/python
  tests/gui_project_bridge_smoke.py --launcher LAUNCHER --close-decision DECISION`.
  **13 ejecuciones con salida 0:** save/cancel en los seis launchers y discard
  en LANIP. El arnés espera fin del verificador y drena los hilos nuevos no daemon
  antes de imprimir éxito. Ninguna ejecución final alcanzó el timeout.
- Save confirma datos al reabrir; cancel confirma ventana abierta, datos del VLF
  y workspace pendiente; discard confirma VLF conservado sin el elemento pendiente.
  No se ejecutan save/discard nativos en launchers que no ofrecen esa decisión.
- P90 sigue abierta: falta escaneo, múltiples propietarios/ventanas en cierre,
  integración provisional P98/P99, Windows, gesto X del gestor de ventanas,
  revisión visual e instalables. Sin sesiones GUI registradas en el arnés, no
  certifica notificación de agentes ni entrega de actividad a LANMON.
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


## P94 — idioma de LANCTL/GUI como desplegable (05/11/2026)

- Solicitud expresa: sustituir el campo de texto de idioma por un desplegable.
  Se añade como ajuste de P94, relacionado con P100, sin reutilizar IDs ni
  aumentar el número de entradas abiertas.
- `describe_settings` suministra choices para localization.language desde
  LanguageManager.list(), usando code y native_name. La GUI genérica ya crea
  select cuando existen opciones; no se necesita otro renderizador ni una
  lista estática en JavaScript. Incluye los catálogos cargados por el gestor,
  sin instalar paquetes o cambiar su formato (P121 permanece independiente).
- Conserva el valor del campo y las reglas/persistencia existentes. Leer el
  descriptor no cambia la configuración. Nombres nativos y códigos son
  metadatos; no se añaden textos de presentación ni claves de idioma nuevas.
- `.venv/bin/python -m pytest -q tests/test_settings_window.py` con carga
  automática de plugins desactivada: **5 passed, 0.22 s**. Incluye opciones
  en/es/fr de un gestor controlado, metadatos Unicode, preservación de la
  selección es y configuración intacta, y catálogo real sin proyecto.
- `QT_QPA_PLATFORM=offscreen QTWEBENGINE_DISABLE_SANDBOX=1 .venv/bin/python
  tests/gui_project_bridge_smoke.py --launcher lanctl`: salida 0, Settings
  abierto con más de 50 campos; el campo localization.language es select y
  tiene opciones. Datos temporales, sin navegador visible ni sondeos de LAN.
- Se conservan los cambios P90 previos y el añadido parcial de su prueba de
  escaneo, interrumpido por esta petición. Solo estaba comprobado su caso sin
  proyecto; con proyecto y fallo de descubrimiento siguen sin validar. No se
  atribuye a esta petición ninguna ampliación de validación de escaneo.
- No cambia el guardado de idioma ni añade instalación de idiomas ausentes;
  los idiomas nuevos deben estar cargados en el gestor para ofrecerse. Sin
  compilación, instalación, commit o publicación; pendiente el instalable.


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

Continuación secuencial en `codex/p90-native-close-handshake`, conservando los
cambios locales previos. Se completa el bloque pendiente del arnés Qt de escaneo;
no se declara cerrada P90 ni se certifica un instalable.

- Comando base: `timeout --kill-after=5s 45s env QT_QPA_PLATFORM=offscreen
  QTWEBENGINE_DISABLE_SANDBOX=1 .venv/bin/python
  tests/gui_project_bridge_smoke.py --launcher lanip --scan-fixture FIXTURE`.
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
- Persisten el aviso Qt de liberación del perfil y la actividad pendiente sin
  sesión LANMON registrada en el arnés. No se ocultan ni se consideran resueltos.
- Pendientes: escaneo físico, varios propietarios/cierre, integración provisional
  P98/P99, Windows, gesto X, revisión visual y distribución. Sin cambios en
  contratos públicos, recursos de idioma o puntos de error del producto.

## P123 — columna IDF opcional en LANIP GUI (07/11/2026)

Implementado en fuentes, sin reconstruir instalables. `GuiApi._serialize`
expone `idf` separado del identificador interno `id`. La tabla y el selector
Columnas lo presentan; las preferencias nuevas y las antiguas sin esa clave lo
ocultan inicialmente. Una preferencia explícita se conserva. La vista Completa
incluye IDF; Esencial lo oculta. Se utiliza `textContent` para los datos.

- Pruebas backend: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest
  -q tests/test_desktop_gui.py`: **17 passed**; incluye IDF presente/vacío e
  identidad interna conservada.
- Prueba real en Chromium: `LANCTL_GUI_BROWSER_TESTS=1
  PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 LANCTL_CHROMIUM_EXECUTABLE=RUTA_CHROMIUM
  timeout --kill-after=5s 45s .venv/bin/python -m pytest -q
  tests/test_idf_column_browser.py`: **1 passed**. Comprueba inicio oculto,
  preferencias antiguas, valor AB-12, activar/desactivar, recarga y conservación
  de la preferencia MAC. Una ventana, sin servicios ni datos personales.
- Primer intento sin ruta explícita: falló porque Playwright esperaba Chromium
  1248, ausente. Se repitió con el headless shell 1234 ya instalado, sin descargar
  navegadores. No se atribuye ese fallo al producto.
- Idiomas: IDF es un identificador técnico sin traducción, como IP/MAC. El valor
  ausente reutiliza `LANCTL.COMMON.VALUE.NONE`. Auditoría regenerada y comprobada;
  catálogos bilingües vigentes, 2539 claves, sin nuevas cadenas de producto.
- Catálogo de errores regenerado/comprobado (1809 puntos; desplazamiento de
  líneas, sin nuevos orígenes), Ruff check y format de los tres Python afectados,
  referencias CLI/web e higiene correctos. La referencia web necesitó regenerarse.
- RAM disponible inicial 2916 MiB y final 2920 MiB, swap usada 0. Sin ejecución
  paralela, builds, cambios de preferencias reales, commits o publicaciones.
- P123 queda en fuentes implementadas/entrega pendiente. Revisión visual nativa
  e instalables no certificados por esta prueba de navegador. Cambios anteriores
  conservados, incluidos los archivos locales de idiomas de prueba.

## P90 — cierre con una segunda ventana Qt abierta (07/11/2026)

Se añade `--close-peer` al arnés `tests/gui_project_bridge_smoke.py`, condicionado
por `--close-decision`. Abre solo dos ventanas: el launcher elegido y LANMON
(LANWIRE si el primero fuera LANMON). No cambia el protocolo del producto.

Tres recorridos finales correctos, cada uno en un proceso secuencial:
`timeout --kill-after=5s 45s env QT_QPA_PLATFORM=offscreen
QTWEBENGINE_DISABLE_SANDBOX=1 .venv/bin/python tests/gui_project_bridge_smoke.py
--launcher lanip --close-decision DECISION --close-peer`, para `save`, `discard`
y `cancel`. Todos terminan con código 0 y `closePeerChecked=true`.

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
- Persisten los avisos Qt del perfil y de actividad sin sesión LANMON registrada.
  Este ensayo no registra propietarios en el coordinador: no demuestra el cierre
  entre procesos, la integración P98/P99 ni el último propietario provisional.
  Tampoco certifica Windows, gesto X, red física, revisión visual o instalables.
  P90 permanece abierta y no se confunden ventanas con propietarios registrados.

## P98/P99 — descubrimiento compartido del entorno provisional (07/11/2026)

Se añade `shared_provisional_workspace` en `core/projects/provisional.py`.
Selecciona el mismo borrador para launchers GUI registrados del principal,
mediante un índice `shared-<hash del principal>.json` con `schemaVersion: 1`,
principal e identidad UUID del borrador. El índice tiene bloqueo entre procesos;
la incorporación respeta la guarda de propietarios existente. No se persiste la
configuración global, no se importan datos históricos ni se selecciona un VLF.

Comportamiento comprobado:
- Incorporaciones concurrentes comparten un único directorio y conservan datos.
- Durante una decisión de cierre se rechaza la incorporación; cancelar la libera.
- Tras cierre confirmado se crea otro borrador, conservando todos los archivos
  anteriores. Si desaparecen los propietarios sin cierre, se recupera el mismo
  borrador y su inventario, sin convertir la caída en permiso para borrarlo.
- Referencias ausentes/corruptas y metadatos inválidos producen error sin sustituir
  el inventario ni el índice. Sesiones desconocidas o CLI no crean un entorno.
- Dos procesos Python independientes, registrados en el mismo coordinador,
  convergen al mismo UUID. Son trabajadores pequeños con timeout de 15 segundos,
  sin Qt, navegador, sondeo de red ni builds.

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

**Alcance parcial:** este servicio todavía no se invoca automáticamente desde el
arranque de las ventanas. Queda integrar su selección con las operaciones GUI,
la propagación entre procesos y la decisión/cierre nativo del último propietario,
además de la transición a VLF. P98/P99 permanecen abiertas; no se presenta este
avance como activación completa del modo provisional.

## P98/P99 — operaciones GUI bajo contexto provisional (07/11/2026)

`provisional_operation` ya entregaba las rutas aisladas, pero no vinculaba por sí
mismo el `load_config()` utilizado por los servicios existentes. Se incorpora
`project_operation(settings)` dentro de la guarda de propietarios. Así, llamadas
anidadas usan el mismo snapshot; otro proyecto en curso se rechaza mediante su
identidad antes de ejecutar la operación. El contexto se restaura incluso ante
excepción, y la guarda sigue impidiendo escrituras durante la decisión de cierre.

Regresiones añadidas a `tests/test_shared_provisional.py`:
- Inventario local previo, borrador compartido por dos propietarios registrados:
  creación/edición/eliminación LANIP y creación/lectura LANWIRE mediante las APIs
  reales. Todos esos cambios quedan en el borrador; configuración e inventario
  local se comparan byte a byte y permanecen iguales al salir.
- Contexto ajeno rechazado sin redirigirlo; excepción conserva/restaura el contexto
  anterior y libera la guarda; anidación en el mismo borrador permitida.

`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout --kill-after=5s 45s .venv/bin/python
-m pytest -q tests/test_shared_provisional.py tests/test_provisional_owners.py
 tests/test_provisional_workspace.py tests/test_project_sync.py`:
**41 passed, 1 skipped en 2.63 s**. Primera prueba exploratoria falló por consultar
`name` en una fila resumida LANWIRE que identifica el registro mediante `id`;
se corrigió el supuesto del test para usar el ID devuelto por la creación.
No se cambió la API del producto para satisfacer ese supuesto.

Ruff check/format correctos. Catálogo de errores regenerado y comprobado
(1814 puntos; nuevo rechazo conserva la clave INVALID existente), auditoría de
idiomas regenerada/comprobada, catálogos bilingües vigentes. Referencias CLI/web,
higiene y diff check comprobados. No hay nuevos textos, contratos públicos ni
cambios de formatos persistentes.

La integración sigue siendo parcial: el arranque/selección de ventanas todavía
no activa automáticamente esta operación provisional. Falta conectar su alcance
al ciclo GUI completo, las preferencias y sus ámbitos, los trabajos de fondo,
la transición a VLF y la decisión/cierre nativo del último propietario P99.
Las pruebas usan APIs Python y datos temporales; no acreditan RPC/Qt ni instalables.
Sin builds, publicaciones o modificaciones de datos personales.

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

Comprobación acotada, sin GUI ni builds:
`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout --kill-after=5s 45s .venv/bin/python
-m pytest -q tests/test_shared_provisional.py tests/test_provisional_owners.py
 tests/test_provisional_workspace.py tests/test_project_sync.py`:
**45 passed, 1 skipped en 2.59 s**.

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

Sigue siendo trabajo de servicios: no se activa el entorno provisional en las
ventanas ni se declara completa la integración GUI P98/P99. Las pruebas usan
datos temporales y no acreditan destrucción Qt, Windows o instalables. Sin builds,
publicaciones, commits ni alteración de datos personales.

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

Integración todavía parcial: los hosts no activan automáticamente el borrador
ni asignan este enlace tras un diálogo real de guardado. Los eventos simulados
no acreditan Qt, varios procesos nativos, Windows o instalables. No se publica,
compila, integra en main ni modifica datos personales.

## P124 — contenedor web LAN con las GUI existentes (08/11/2026)

Implementación en `experimental-gui`: contenedor `/lanctl/` con menú plegable,
seis rutas y marcos del mismo origen que cargan `suite.html`, `index.html` o
`launcher.html`. Se reutilizan las API SuiteApi, DesktopApi y LauncherApi mediante
un adaptador HTTP con listas explícitas, RBAC, CSRF, contexto de proyecto y
estado de bóveda separado por sesión. No se añaden IDs públicos del Core ni
formatos de persistencia. Los textos nuevos usan las fuentes bilingües y sus
catálogos generados: 2563 claves por idioma. Catálogo de errores: 1834 puntos.

Comando: `.venv/bin/python -m pytest -q tests/test_lan_web_suite.py
 tests/test_access.py tests/test_launcher_gui.py tests/test_gui.py
 tests/test_gui_support.py --tb=short`: **63 passed, 7 skipped,
20 deselected en 8.46 s**. Se comprueban servicios reales de las seis vistas,
selección compartida, contexto obsoleto, escrituras de inventario físico,
autorización de métodos anidados, aislamiento de bóveda, rutas HTTPS,
autenticación, CSRF y origen. Ruff y formato de los Python afectados, sintaxis
JavaScript, generadores de idiomas, auditoría, catálogo, referencias CLI/web,
higiene y diff comprobados. No se ha ejecutado la suite completa.

Desplegado en `/opt/lanctl-experimental-gui` de la RPi5 con copia de seguridad
bajo `/var/backups/lanctl-web/`. Se cambió la instalación del mismo paquete a
editable para que el servicio cargue ese clon, conservando su entorno y datos.
`lanctl-web.service` activo. Recorrido del navegador: inicio de sesión existente,
carga de LANCTL/LANIP/LANWIRE/LANACCESS/LANRACK/LANMON, tema verde grafito,
barra plegada y desplegada y regreso al panel. Sin errores de consola observados.
No se ejecutaron escaneos ni se modificaron credenciales o proyectos reales.
El ámbito de servicio continúa sin proyecto; el proyecto compartido se verifica
con proyectos temporales en las pruebas automatizadas.

Pendientes: proxy inverso `core.lan/lanctl/`, recorrido exhaustivo de operaciones,
Windows, móviles y nuevos instalables. La prueba en navegador no acredita todos
los controles nativos; las acciones exclusivas del escritorio no se exponen.
No se modifican Pi-hole, DNS, WireGuard ni sus puertos. No se publica ni se hace
commit/push en esta intervención.

### P124 — menú sin scroll y navegación entre servicios (08/11/2026)

Menú con altura dinámica y seis filas que se compactan en pantallas bajas,
conservando el orden. Plegado completo, Configuración general reutilizando
la ventana existente, proyecto activo y enlaces inferiores del despliegue.
Las direcciones se suministran mediante tres variables de entorno del servicio,
validadas como HTTP/HTTPS sin credenciales; nunca se deriva una web del puerto
UDP de WireGuard. Las instalaciones sin URL muestran etiquetas inactivas.
No se cambia el contrato del Core ni el formato de datos.

`.venv/bin/python -m pytest -q tests/test_lan_web_suite.py tests/test_access.py
 --tb=short`: **34 passed en 7.09 s**, incluida regresión de enlaces con
protocolos no permitidos, credenciales, puerto inválido y controles en la URL.
Ruff/formato y sintaxis JS correctos; catálogos con 2565 claves por idioma,
catálogo de 1835 puntos de error, referencias CLI/web e higiene comprobados.
No se ejecuta la suite completa por este ajuste de presentación.

Desplegado en la RPi5 con copia de seguridad. La sesión existente abre los
ajustes generales desde LANIP; el diálogo original muestra sus 68 opciones y
se cierra sin guardar. Se comprueba el menú sin scroll y el contenido con ancho
útil en pantalla estrecha y baja, además de la vista normal. Las medidas del
DOM verifican alturas sin desbordamiento (600/600, 360/360 y 320/320 píxeles),
los seis launchers y los enlaces dentro del área visible. Se restaura el tamaño
del navegador al terminar.
Las direcciones se localizan leyendo la configuración y páginas existentes de
la RPi: `/hardware/`, `/admin/` y `/vpn/` del acceso común `https://core.lan`.
Se configura únicamente un drop-in del servicio LANCTL con esos tres enlaces;
no se modifica Caddy, Pi-hole ni WireGuard. La prueba comprueba sus destinos,
no acredita autenticación ni todas las funciones de los otros servicios.

## P98/P99 — adaptador de cierre con ventana Qt real (09/11/2026)

Nuevo `tests/gui_provisional_close_smoke.py`: una única ventana pywebview/Qt
oculta y una API mínima. Usa el NativeClose real, RPC de preparación, recibo por
state y evento closed reales; coordinador, borrador, reserva y VLF temporales.
El callback de destrucción comprueba que el propietario y la reserva aún
existen. Tras el evento se comprueba su liberación; ante rechazo, recuperación
del acceso al borrador y conservación de su inventario. No se sondea ninguna red.

Cuatro ejecuciones independientes, secuenciales y con salida 0:

`QT_QPA_PLATFORM=offscreen QTWEBENGINE_DISABLE_SANDBOX=1 PYTHONPATH=src
 timeout --kill-after=5s 40s .venv/bin/python tests/gui_provisional_close_smoke.py`
con argumentos:
- `--decision discard`: último propietario, cierre y fuente retenida.
- `--decision save`: VLF guardado y reapertura con el IDF esperado.
- `--decision discard --peer`: retira solo al dueño de la ventana; el segundo
  propietario registrado conserva el entorno. No es otra ventana/proceso.
- `--decision discard --reject`: rechazo controlado, conserva ventana hasta
  comprobar error original y recuperación; el driver cierra después su ventana.

La primera ejecución exploratoria detectó que webview.start puede retornar
antes de terminar la comprobación del trabajador. Se añadió una espera acotada
al evento de verificación; no se alteró el comportamiento del producto.
Ruff inicialmente detectó una supresión BLE001 innecesaria en el smoke; retirada.

Advertencias del entorno: Vulkan no disponible en offscreen y, en tres
recorridos, `Release of profile requested but WebEnginePage still not deleted`.
Los procesos finalizaron con salida 0 y sus comprobaciones pasaron; el aviso de
limpieza QtWebEngine queda pendiente, no se declara resuelto por estas pruebas.

Ruff check/formato, catálogo de errores (1835 puntos vigentes del árbol),
auditoría de idiomas e higiene correctos; no se introducen errores de producto,
textos visibles, formatos o contratos nuevos. Solo se añade un driver de pruebas
y documentación; no exige regenerar idiomas/referencias ni ejecutar suite general.
Sin builds, publicaciones, commits o modificaciones de datos personales.

P98/P99 permanece parcial: este smoke verifica el adaptador con Qt, no las
páginas completas, arranque/selección automática del borrador, diálogo de nombre
y destino, acciones de cada launcher, dos ventanas/procesos ni Windows/instalables.


## P128 — Guardar en LANRACK y LANWIRE (10/11/2026)

Rama temporal `codex/p128-launcher-save`, sin commit ni publicación. Se conservan
los cambios anteriores de web LAN/P100, los catálogos de prueba y todos los datos
personales. No se ha modificado ningún proyecto real para esta tarea.

- Causa reproducida: `refresh()` de `gui/launcher.js` ocultaba expresamente el
  botón cuando el launcher era LANWIRE o LANRACK, incluso con proyecto activo.
  No era una ausencia del RPC ni se atribuye a recorte adaptable.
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
- Recorridos Chromium usan la página de producción con RPC al backend real:
  botón a 780×560, foco y Enter, etiqueta inglesa/española, edición de dimensiones
  por formulario en LANRACK, guardado y reapertura; rechazo de contexto antiguo,
  error visible y botón reutilizable, visible/deshabilitado sin proyecto.
  Solo proyectos/directorios temporales. No certifica Qt ni ejecutables.

Validaciones y limitaciones del bloque:

- `LANCTL_GUI_BROWSER_TESTS=1 LANCTL_CHROMIUM_EXECUTABLE=... .venv/bin/python
  -m pytest -q tests/test_launcher_save.py`: 8 pruebas correctas con Chromium
  local (ruta proporcionada mediante la variable ya utilizada por otros tests).
- `.venv/bin/python -m pytest -q tests/test_launcher_gui.py
  tests/test_physical_project_persistence.py tests/test_physical_save_modes.py
  tests/test_project_sync.py`: 86 correctas, 2 omitidas (recorridos opcionales).
- Una ejecución ampliada con todos los recorridos de navegador activados obtuvo
  74 correctas y un fallo de infraestructura en `test_project_sync.py`: requiere
  `channel="msedge"`, ausente en este equipo. No se cambió ni relajó esa prueba.
- No se recompilaron instalables ni se certificó Windows/Qt. P128 permanece
  abierta para ese recorrido nativo; la corrección en fuentes sí está aplicada.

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


## Revisión solicitada de estructura y edición GUI — 10/11/2026

Informe: `GUI-EDITING-COVERAGE-REVIEW.md`. Rama documental temporal
`codex/gui-editing-coverage-review`; conserva los cambios anteriores de P128,
web LAN e idiomas. Sin cambios operativos ni edición de proyectos personales.

Cobertura: seis launchers; páginas productivas, orden de scripts/overrides,
servicios y campos editables, RPC y contexto, entidades lógicas/físicas,
preferencias locales y datos VLF. Se distinguen opciones presentes, diferencias
de alcance, campos protegidos y validación nativa pendiente.

Hallazgos trazables: P130 (menú por unidad), P129 (dos entradas a la misma ficha),
P125 (eliminación de proyectos), CRUD de grupos incompleto en GUI de LANIP,
perfiles/asignaciones de LANMON sin editor dedicado, descripción/documentación
de LANRACK anticuadas y complejidad de extensiones globales de frontend.
No se declara resuelta P127 ni se crean IDs públicos o requisitos de paridad
no acordados. El backlog enlaza el informe sin cerrar tareas por inspección.

Pruebas nuevas de esta revisión, con datos temporales:

- Seis módulos de servicios/formularios físicos, alta manual y settings:
  58 correctas, 7 omitidas (navegador opcional).
- `tests/test_view_editing.py`: 20 correctas (edición lógica/credenciales).
- Chromium mediante `LANCTL_CHROMIUM_EXECUTABLE`, pruebas de P128, alta manual
  y Settings: 12 correctas.
- Recorridos históricos P82 (LANMON/LANIP y credenciales): 2 correctas,
  2 deseleccionadas al repetir los casos investigados con idioma español
  explícito y catálogo instalado en el directorio temporal.
  Estos tests solicitan msedge: solo en el proceso de revisión se adaptó
  `BrowserType.launch` al Chromium local; sus aserciones no se modificaron.
  No constituye validación Edge/Windows.
- La primera ejecución histórica sin fijar idioma obtuvo 2 fallos y 1 correcto
  antes de interrumpir las esperas restantes: buscaba «Cambios guardados.» y
  «Actualizar» en español. Con la preparación explícita ambos casos pasan.
  Se registra la dependencia de idioma de esas pruebas; no se atribuye a un
  fallo de persistencia ni se presenta el primer intento como suite limpia.

No se ha ejecutado la suite completa ni se certifican Qt, instalables o toda
combinación de equipo/tema/escala/tamaño. Las pruebas de servicios no cierran los
requisitos visuales. Referencia web regenerada por el informe y el backlog.

- Recorrido físico LANRACK con feedback LANWIRE:
  `test_real_rack_editor_tray_movement_and_wire_feedback`: 1 correcto (4,24 s),
  con el mismo adaptador de lanzamiento a Chromium y preparación española.
  Comprueba alojar dispositivos en bandeja, mover, editar y reflejar cambios en
  la base física compartida. Sin cambios en los tests o el código productivo.

Controles documentales de la revisión: referencias CLI/web, higiene y
`git diff --check` correctos. Sin commit, fusión ni publicación.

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

Pruebas de navegador, una instancia Chromium y dos casos secuenciales:
`LANCTL_GUI_BROWSER_TESTS=1 LANCTL_CHROMIUM_EXECUTABLE=/home/victor/.cache/ms-playwright/chromium_headless_shell-1234/chrome-headless-shell-linux64/chrome-headless-shell
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout --kill-after=5s 45s .venv/bin/python
-m pytest -q tests/test_rack_unit_menu.py`: **2 passed en 5.35 s**.
Comprueban ambas vistas, edición del ocupante sin renombrar el rack, teclado,
alta en U5, asignación del ID existente a U7, traslado U7→U9 cancelado y confirmado,
y alta de 2U en U12 de un rack de 12U rechazada sin cambios de inventario.
Primer intento reveló que rack-skins reemplaza la elevación base; se incorporaron
los atributos también allí y se ajustó la selección a la U inicial del frente.

Regresiones acotadas:
`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout --kill-after=5s 40s .venv/bin/python
-m pytest -q tests/test_physical_placement.py tests/test_lanrack.py
 tests/test_launcher_gui.py`: **42 passed, 1 skipped en 2.21 s**.

Siete mensajes bilingües nuevos en la fuente GUI, catálogos/fallback regenerados
(2572 claves por idioma). Ruff Python check/formato, catálogo de errores (1835
puntos, sin cambio de errores Python), auditoría de idiomas regenerada/comprobada,
referencias CLI/web e higiene correctos. Los errores JavaScript utilizan las
claves de idioma y el puente existente; no se inventan IDs públicos. No cambian
formatos persistentes ni se modifican datos reales. Sin builds, commits o push.

Pendientes: validación Qt/instalables, despliegue web, revisión visual manual y
certificación exhaustiva de idiomas. Pruebas con datos temporales; no equivalen
a entrega del instalador. Se mantiene P130 abierto por validación/entrega.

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

Mismo comando de navegador de P130: **2 passed en 6.65 s**. Ruff check correcto;
auditoría regenerada/comprobada, catálogo de errores e higiene comprobados.
Sin textos nuevos ni cambios de persistencia, IDs públicos o datos personales.
Qt/instalables y entrega siguen pendientes; no se añade otra tarea duplicada.

## P130 — menú contextual junto al cursor (10/11/2026)

Por solicitud visual del usuario, las acciones de unidad dejan de usar el diálogo
centrado. Se presentan en un menú flotante anclado a clientX/clientY; con teclado,
a la unidad enfocada. Posición limitada al viewport, colores del tema, encabezado
rack/U, opciones verticales y Asignar deshabilitado en unidades ocupadas.
Se cierra al pulsar fuera, Escape, Tab, desplazar o redimensionar; flechas y
Home/End recorren las opciones activas. Restaura foco y elimina listeners mediante
AbortController. Las acciones abren los formularios existentes después de retirar
el menú. Sin nuevos textos ni cambios de servicios/persistencia.

Regresión Chromium de P130 adaptada al menú flotante: **2 passed en 7.27 s**,
ambas vistas; añade comprobación de límites del viewport, ausencia de diálogo
modal al abrir el menú y cierre con Escape. Conserva recorridos de edición,
creación, asignación y bandejas multi-U. Captura del navegador inspeccionada:
menú visible junto al frente y acorde con el tema. Ruff y formato Python,
auditoría de idiomas regenerada/comprobada, higiene y diff check correctos.
Qt/instalables siguen pendientes; no se compila ni publica.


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

Comando Chromium de P130: **2 passed en 9.27 s**, ambas vistas; mantiene los
recorridos anteriores de crear, editar, trasladar y colisión de varias U.
Ruff, auditoría de idiomas, catálogo de errores (1835 puntos), higiene y diff
check correctos. Solo datos temporales, sin builds ni publicación. Qt/instalables
y entrega permanecen pendientes. No se declara un fallo de catálogo reproducido
porque los tipos ya estaban presentes; se corrige el acceso contextual ausente.


## P130/P131 — tipo Switch, puertos reales y montaje en bandeja (10/11/2026)

Solicitud del usuario sobre el selector de alta física: separar categoría y
puertos, ofrecer combinaciones RJ45/SFP y reservar el montaje directo en U a
los equipos adecuados. Rama temporal `codex/rack-switch-port-profiles`; se
conservan los cambios locales previos y los proyectos personales no se modifican.

- `wire-gui.js`: Tipo Switch y segundo desplegable Configuración de puertos.
  Fuente compartida en `topology.switch_creation_profiles`, publicada por el
  bootstrap del launcher. El filtro de alta desde U solo ofrece perfiles
  rackmount; routers/OTG no se ofrecen ahí. El alta independiente conserva
  sobremesa 5/6/8 RJ45 y routers para alojarlos en bandejas existentes.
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

Suite general: `.venv/bin/python -m pytest -q` no completada. Mostró cuatro
indicadores de fallo antes de quedar esperando alrededor del 86 %; no emitió
resumen que permita identificar/atribuir esos fallos. Tras unos cuatro minutos
se interrumpió el proceso propietario (SIGINT). Terminó con código 139 y traza
de QtWebEngine en `webview/platforms/qt.py:closeEvent`, durante
`test_suite_entrypoints.py::test_lanmon_defaults_to_status_and_forwards_monitor_arguments`,
que había entrado en `launcher_gui.run_gui` desde el arranque LANMON. No se
certifica una suite limpia ni se atribuye esa traza a los perfiles nuevos sin
investigación. Las pruebas específicas y la selección relacionada anteriores
sí terminaron correctamente; no se deshabilitaron aserciones por este bloqueo.

Las comprobaciones de Chromium no certifican Qt, Windows ni instalables. No hay
compilación, commit, fusión, publicación ni cambios en ramas estables.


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

Evidencia: `tests/test_switch_port_profiles.py` comprueba matriz exacta, conteos,
medio óptico, nombres únicos, compatibilidad histórica y restricciones.
Dos recorridos Chromium ES/EN comprueban los conjuntos exactos de opciones
(5/15/6), selección dependiente, alta de 24+4 y de 48 SFP, montaje de este último
y 48 conectores de frontal en el DOM; no hay errores de JavaScript.
Con P130/P128: **46 passed en 23,76 s**. Selección de servicios físicos,
creación, topología, skins, launchers, dimensiones y persistencia:
**97 passed, 5 skipped en 5,74 s**.

Generados de idiomas/bundle/fallback y auditoría P100 regenerados y comprobados;
catálogo de errores regenerado (1836 puntos). Ruff y formato global correctos
(626 archivos). No se repite la suite general bloqueada en Qt en el bloque
anterior; no se certifican Qt/Windows ni instalables, ni se compila/publica.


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

Validación: pruebas de catálogo, persistencia, ocupación y navegador ES/EN en
`tests/test_switch_port_profiles.py`, menús de U y guardado compartido. No se
recompilaron instaladores ni se certificó Qt nativo/Windows en este ajuste.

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

Verificación de desplazamiento: 54 pruebas correctas en 22,80 s con Chromium,
incluidos ES/EN, posición inicial desde el clic, botones, límites, actualización
por altura/tipo, clasificación entorno y guardado real de la U ajustada.
Ruff, formato, idiomas, auditoría, catálogo de errores, referencias e higiene
correctos. Sin compilación de instaladores ni prueba Qt nativa en este ajuste.


### Servidor configurable en creación (2026-11-10)

Servidor ofrece cantidad de puertos de red 1–6 (predeterminado 2), altura 1–4 U
(predeterminada 1) y, al final, clasificación, unidad inicial con −/+ e intervalo
ocupado. La altura seleccionada recalcula el intervalo. Cada cantidad genera
puertos LAN1…LANn reales con los valores del preset existente, sin inventar
velocidades ni PoE. El perfil histórico server.2ports conserva su contrato;
los perfiles de 1, 3, 4, 5 y 6 puertos son aditivos.

Comprobación: 60 pruebas correctas en 25,26 s (perfiles, creación, ocupación,
menús de U y guardado); navegador ES/EN ampliado con creación real de servidor
de 6 puertos, 4 U y posición U6–U9. Sin compilación de instaladores ni validación
Qt nativo/Windows. Formato, Ruff, idiomas, auditoría, errores y referencias se
comprueban mediante las herramientas del repositorio.


### Distribución compacta de tamaño y ocupación (2026-11-10)

El diseño actualizado sustituye las filas de unidad inicial e intervalo separado
por una sola fila: altura, +, intervalo ocupado y −. El intervalo es de solo
lectura; los botones desplazan la posición inicial, conservando la altura.
Servidor conserva altura seleccionable 1–4 U; el resto mantiene sus límites.
Para tipos de altura fija se muestra 1 U. Clasificación queda debajo y oculta
los controles de desplazamiento al seleccionar entorno del rack.

Verificación funcional: 60 pruebas correctas en 25,86 s; se añade comprobación
geométrica ES/EN de alineación y captura del formulario de servidor. Se mantienen
las comprobaciones de guardado real, límites, ocupación y menús. Sin instaladores
nuevos ni certificación Qt nativa/Windows.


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

Pruebas: menú y creación real con y sin skins; conservación de identidad y
puertos al alojar; rechazo atómico de altura excesiva y reducción incompatible.
Sin instaladores nuevos ni prueba Qt nativa/Windows.

Resultado: 80 pruebas correctas en 26,75 s, incluidas las pruebas de ubicación
física, perfiles, menú de bandeja y guardado. Ruff, formato, catálogos, referencias,
auditoría de idiomas e higiene comprobados.

## P134/P135 — revisión estética de frentes y accesorios (12/11/2026)

Alcance solicitado: revisión estética de ambas tareas. Se conserva el árbol
local y la rama codex/rack-switch-port-profiles, sin datos reales ni builds.

P134: en rackFace, panel/switch/router compartían la rama de puertos y el
indicador de alimentación. Aunque rackAutoSkin clasificaba un device.panel
como panel, el resultado se parecía al switch de 24 puertos. Se crea una rama
pasiva con módulos numerados, sin indicador de alimentación. Se mantiene la
clasificación automática y no se sobrescriben perfiles explícitos del usuario.
No se inspeccionó su proyecto, por lo que no se atribuye su caso concreto a una
skin guardada ni se declara completamente resuelto. Además, el perfil solo SFP
usaba el área de rótulos: pasa a la zona derecha disponible; el preview consulta
el nombre del registro cuando no tiene name resumido. Blank ya no dibuja una
ranura horizontal, para que la tapa ciega sea un frente cerrado.

P135: propuesta visual de peine, organizador y panel de ventilación, junto a la
tapa ciega existente. Estos tres SVG son material de revisión, no nuevos tipos
persistentes ni skins seleccionables del producto. El prefijo IDF común y los
subtipos siguen pendientes; no se inventan puertos o se renumeran registros.

Artefactos locales reproducibles con tests/test_rack_visual_review.py:
`/home/victor/.codex/visualizations/2026/10/26/01a179f3-7a70-7b10-a0ff-144f36e2966d/p134-p135-review/`
contiene revision.html y capturas revision-1440.png / revision-980.png. Ambas
capturas se inspeccionaron: los frentes se diferencian, no hay scroll horizontal
y los accesorios no aparentan puertos de red. La hoja está en español; los SVG
reales usan el idioma inglés del fixture. No certifica por sí sola todos los
idiomas, temas, alturas ni densidades del producto.

Prueba nueva con Chromium real (una ventana, datos temporales):
`LANCTL_GUI_BROWSER_TESTS=1 LANCTL_CHROMIUM_EXECUTABLE=/home/victor/.cache/ms-playwright/chromium_headless_shell-1234/chrome-headless-shell-linux64/chrome-headless-shell
LANCTL_VISUAL_REVIEW_DIR=<directorio de artefactos>
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout --kill-after=5s 45s .venv/bin/python
-m pytest -q tests/test_rack_visual_review.py`: **1 passed en 1.29 s**.
Comprueba panel de 24 módulos sin alimentación, switch de 24 puertos con su
indicador, 48 SFP, tapa sin ranura y datos de inventario intactos.

`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout --kill-after=5s 40s .venv/bin/python
-m pytest -q tests/test_rack_skins.py tests/test_switch_port_profiles.py`:
**51 passed, 6 skipped en 1.53 s** (recorridos opcionales de navegador omitidos
en ese comando, además de la nueva prueba de navegador ejecutada aparte).

Ruff/formato del test, auditoría de idiomas regenerada y --check correctos.
Catálogo de errores vigente: 1837 puntos del árbol, sin mover errores Python.
Referencias CLI correctas; web estaba desactualizada y se regeneró/comprobó.
Higiene y diff check correctos. No cambian recursos de idioma, parsers, IDs
públicos ni formatos persistentes por esta revisión. P134 sigue parcial por
matriz visual/Qt/instalables y caso real pendiente; P135 conserva pendiente su
implementación de catálogo y familia IDF. Sin commit, push o publicación.

## P134 — variantes mixtas RJ45 + SFP (12/11/2026)

Tras aceptar la comparativa previa, el usuario solicita revisar perfiles mixtos.
Se sustituye la reserva fija de 100 unidades SVG para SFP por espacio calculado
según sus columnas y una separación de 22 unidades. El bloque RJ45 se adapta
al ancho restante sin entrar en la zona de rótulos; SFP conserva dimensiones
legibles en 2/4/6/8 conectores. También se respeta el ancho de sobremesa.
No se alteran perfiles, conectores de datos ni conexiones.

Regresión Chromium ampliada: 17 combinaciones de 5/8/16/24/48 RJ45 con 2/4/6
SFP, más 48+8 y 50+2. Comprueba número de conectores, bloque RJ45 a partir de
x=440, separación estricta con SFP y límite derecho x<=1160. Mismo comando y
artefactos de la revisión anterior: **1 passed en 1.72 s**. Hoja comparativa
ampliada con 8+2, 24+2/4/6 y 48+2/4/6/8; capturas a 1440/980 px. La de 1440
se inspeccionó visualmente: bloques diferenciados y sin desbordamientos.
Ruff, auditoría regenerada/comprobada, catálogo, higiene y diff correctos.
Sin textos nuevos, errores Python ni cambios de contratos/persistencia.
P134 sigue parcial por pruebas Qt/instalables y matriz visual restante.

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

Prueba nueva tests/test_tray_selector_gui.py con una página real y API real:
inventario inicialmente sin dispositivos; alta de router.gateway, router.otg y
switch de cinco RJ45 desde la misma bandeja; excluye de existentes los ya
alojados allí; los tres aparecen al abrir otra bandeja. Traslado cancelado y
confirmado conserva ID/puertos. Guardado VLF y reapertura en otro workspace
confirman la relación de contención. Datos exclusivamente temporales.

Comando Chromium usado en P130 con tests/test_tray_selector_gui.py y
 tests/test_rack_unit_menu.py: **3 passed en 12.46 s**. Tras incorporar la
comprobación VLF a la nueva prueba, repetida: **1 passed en 3.00 s**.
`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout --kill-after=5s 40s .venv/bin/python
-m pytest -q tests/test_switch_port_profiles.py tests/test_physical_placement.py
 tests/test_physical_project_persistence.py`: **85 passed, 2 skipped en 3.70 s**.

Dos recursos bilingües añadidos; idiomas y recursos de instalador regenerados
y comprobados (2597 claves por idioma). Ruff check/formato, auditoría regenerada
y --check, catálogo vigente (1837 puntos), referencias CLI/web e higiene correctos.
Nuevos rechazos JS usan claves existentes y el puente de diagnóstico vigente;
no se añaden IDs de error paralelos ni cambia la persistencia/contrato público.

P133 pasa a parcial: flujo corregido y pruebas de fuente, pero aún sin reproducir
el inventario/instalable del usuario ni certificar Qt y distribución. No se toca
su proyecto, no se compila ni se publica. No se afirma que un fallo de filtros
quedara reproducido cuando los datos temporales ya estaban admitidos.

## P132 — PDU Schuko / IEC C13 (12/11/2026)

Implementado powerOutlets opcional {schemaVersion:1,type:schuko|iec-c13,count:1..24}
en el elemento PDU, conservando ID, ubicación, altura y puertos. Validación
compartida en core/power_outlets.py, aplicada por WireGuiService y al leer la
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

`LANCTL_GUI_BROWSER_TESTS=1 LANCTL_CHROMIUM_EXECUTABLE=/home/victor/.cache/ms-playwright/chromium_headless_shell-1234/chrome-headless-shell-linux64/chrome-headless-shell
LANCTL_PDU_REVIEW_DIR=/home/victor/.codex/visualizations/2026/10/26/01a179f3-7a70-7b10-a0ff-144f36e2966d/p132-review
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout --kill-after=5s 45s .venv/bin/python
-m pytest -q tests/test_pdu_outlets.py`: **2 passed en 1.90 s**.
Prueban valores inválidos sin modificar el elemento, compatibilidad antigua,
alta Schuko, edición IEC, conteo SVG y guardado/reapertura VLF con metadatos.
Captura pdu-outlets.png inspeccionada; artefacto local, no archivo de inventario.

`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout --kill-after=5s 40s .venv/bin/python
-m pytest -q tests/test_rack_skins.py tests/test_switch_port_profiles.py
 tests/test_physical_idf_database.py tests/test_physical_project_persistence.py`:
**94 passed, 6 skipped, 5 subtests passed en 4.76 s**.
Ruff detectó imports y variable sobrante en el test inicial: corregidos; check y
formato de cinco archivos afectados correctos. Cuatro recursos bilingües nuevos;
catálogos/fallback e instalador regenerados, 2601 claves por idioma. Catálogo de
errores regenerado/comprobado: 1839 puntos. Auditoría regenerada/comprobada,
referencias CLI/web, higiene y diff check comprobados.

Quedan Qt/instalables, entrega y matriz visual completa de alturas/temas.
Pruebas con datos temporales, sin datos personales, builds, commit o publicación.
P132 sigue abierta por validación/entrega; no se declara distribuida.

## P136 — separación de vistas físicas/lógicas en GUI (12/11/2026)

Se añade inventory_visibility como política de presentación, sin filtrar los
load/all usados por mutaciones. LANRACK conserva todos los registros. Bootstrap
LANWIRE filtra bandejas, peines, organizadores, ventilación, PDU y SAI sin IP;
conserva switches no gestionables y enlaces. LANIP/GUI consulta el inventario
físico por IDF (sin coincidencias por nombre), aplica la regla a sus filas y
recuenta su resumen. LANACCESS filtra dispositivos/credenciales vinculadas en
su snapshot, manteniendo archivos; LANMON filtra su inventario presentado,
sin eliminar muestras o informes históricos. La IP lógica vinculada también
cuenta para determinar visibilidad. Registros sin vínculo IDF permanecen como
están; no se deduce identidad o no-gestión por ausencia de IP.

management={schemaVersion:1,managed:bool} es opcional. Se valida al editar y al
leer IDF; campos ausentes conservan clasificación desconocida. El editor del
switch ofrece Gestionable / No gestionable / Sin especificar; volver a Sin
especificar retira solo ese metadato. LANWIRE excluye los tipos reservados del
alta. Los equipos alojados siguen visibles; su ubicación se conserva al editar
otros campos y se gestiona desde LANRACK. Se omite el grupo visual de bandeja
en el diagrama LANWIRE, conservando la colocación en rack y sus enlaces.

Pruebas nuevas tests/test_inventory_visibility.py: matriz por tipo/gestión/IP,
API GUI con inventario físico y lógico vinculado, archivos idénticos tras leer,
router alojado y cable físico a switch no gestionable conservados; activar IP
del SAI o gestión del switch cambia visibilidad. LANACCESS conserva equipos
lógicos alojados. Reapertura VLF conserva metadata y política. Navegador real
comprueba catálogo filtrado, clasificación editable, LANRACK completo y edición
del router alojado sin perder tray. El montaje del test de enlace inicialmente
eligió un puerto OTG incompatible con cobre; se usa router y puerto compatible,
sin cambiar las reglas del producto para el test.

Resultados acotados (con el Python del entorno y PYTEST_DISABLE_PLUGIN_AUTOLOAD=1):
- Chromium, tests/test_inventory_visibility.py, **9 passed en 2.02 s** antes de
  añadir el caso VLF; todos con datos temporales y una ventana a la vez.
- Tests de visibilidad/PDU/menú/bandejas con navegador: **14 passed en 14.52 s**.
- test_launcher_gui, test_switch_port_profiles, test_physical_project_persistence,
  test_desktop_gui, test_inventory_visibility, test_http_session_headers:
  **113 passed, 4 skipped en 6.48 s**.
- Visibilidad/acceso/launchers tras filtro LANACCESS: **55 passed, 2 skipped en 8 s**.
- Visibilidad con el caso VLF añadido: **9 passed, 1 skipped en 0.40 s** (navegador
  omitido en este último comando, ya ejecutado por separado).

Seis regresiones antiguas de altura suponían que accesorios estaban en el
snapshot LANWIRE; se actualiza su lectura a LANRACK, manteniendo comprobaciones
de altura y colisión. Tests PDU y menú leen datos completos del servicio para
inspeccionar almacenamiento; la interacción PDU se realiza desde LANRACK.
La primera prueba de editor usó un registro sin revision; corregida para usar
el payload GUI versionado, sin relajar la guarda del producto.

Cinco recursos de idioma nuevos, catálogos/fallback e instalador regenerados
(2611 claves). Ruff check/formato comprobados; errores regenerados/comprobados,
1843 puntos; auditoría regenerada/comprobada, referencias CLI/web, higiene y diff
check correctos. La referencia web estaba obsoleta y se regeneró. No hay cambios
en parsers o IDs públicos, borrados de datos, builds, commits o publicaciones.

P136 permanece parcial: política aplicada en estas vistas GUI (incluidos clientes
web que reutilizan las API), no extendida aún a listados CLI/TUI. Pendiente Qt,
matriz completa en todas las interfaces y entrega en instalables. No se declara
que todos los launchers/interfaz estén certificados ni se usa filtro como permiso.

## Switch existente sin puertos — 12/11/2026

Causa comprobada: la incorporación puntual de identidades LANIP conservó IDF,
nombre e IP como elementos genéricos con puertos desconocidos. Nuevo elemento
reserva otro IDF; no completa un registro existente. Se añade una acción en la
ficha LANWIRE/LANRACK para completar un elemento/switch sin puertos usando un
perfil real mediante wire_update/rack_element, conservando ID y ubicación.
No hay método RPC nuevo ni cambios de IDs públicos o formato persistente.
Se añade el perfil explícito 26 RJ45 + 2 SFP confirmado por el usuario.

`.venv/bin/python -m pytest -q tests/test_existing_switch_profile.py
 tests/test_switch_port_profiles.py tests/test_launcher_gui.py
 tests/test_physical_placement.py --tb=short`: **94 passed, 3 skipped en 3.42 s**.
Incluye ambas API, identidad lógica intacta, altura/ubicación conservadas,
perfiles mixtos y heredados, revisión obsoleta y rechazo atómico de perfiles
inválidos o de equipos ya configurados. La primera ejecución del catálogo
exacto falló al incorporar 26+2; se amplía la expectativa de 26 a 27 perfiles
con esa combinación explícita, manteniendo todas las anteriores.
Sintaxis JS, Ruff/formato, catálogos, auditoría, referencias e higiene se revisan.
No se ejecuta la suite completa; el nuevo botón no tiene recorrido nativo Qt
ni Windows verificado en esta intervención. Requiere reabrir los launchers para
cargar las fuentes nuevas; no se recompilan instaladores.

Datos de MyHome1 corregidos con autorización del usuario: SW-01, IP terminada
en .253, pasa de elemento genérico a switch con 26 RJ45 y 2 SFP; se conservan
la ubicación elegida, datos lógicos y los demás registros físicos. Mismo número
de elementos, sin duplicar IDF. Copia previa en el directorio de respaldos del
usuario; guardado VLF forzado y verificado. Ningún dato personal se versiona.
La sincronización automática de futuras altas sigue pendiente.

## Skins de accesorios y deformación horizontal — 12/11/2026

Integrados los frentes de peine, organizador y ventilación en rack-skins.js,
catálogo, selector, validación compartida y alta de los tipos físicos existentes.
Las formas proceden de la revisión anterior; no crean conectores ni cambian
identidad o ubicación. El modo automático identifica el tipo; un frente explícito
anterior se conserva hasta que el usuario lo cambie. El prefijo común P135
sigue pendiente. No se migran proyectos del usuario.

Se elimina `preserveAspectRatio=none`: todos los frentes escalan uniformemente.
La elevación limita el ancho por la altura U disponible y se centra en ventanas
anchas. El ajuste lee el ancho del canvas, evitando realimentación al limitar
el propio armario. Se amplía la regresión opcional del navegador para comprobar
escalas X/Y iguales. No se modifican dimensiones físicas ni puertos reales.

`.venv/bin/python -m pytest -q tests/test_rack_accessory_skins.py
 tests/test_rack_skins.py tests/test_physical_placement.py
 tests/test_inventory_visibility.py --tb=short`: **34 passed, 5 skipped en 1.96 s**.
Alta, catálogo, guardado/reapertura y elección explícita de un frente anterior
comprobados con API reales en datos temporales. Node ejecuta rackFace/rackSkinOf
reales y valida ocho SVG (1/2 U), ausencia de puertos ficticios y conservación
de elecciones. Revisión visual en navegador de las formas; medida DOM de un
puerto en áreas de 700 y 1232 px: 8.8636 × 7.1591 px en ambos casos.
Es comprobación del renderizador, no recorrido Qt nativo/Windows completo.
No se ejecuta la suite completa ni se reconstruyen instaladores o despliega RPi.

Comprobación adicional del ajuste completo: elevación de 18 U generada por
rackSkinElevation y dimensionada por rackFitElevation reales en el navegador.
Con canvas ancho, altura de fila 30 px y ancho de armario 432 px, el cociente
ancho/alto de un RJ45 es 1.238099 frente al 1.238095 definido en el SVG.
No hay escalado horizontal independiente. Se conserva el desplazamiento vertical
cuando la altura mínima del rack supera el espacio disponible.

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

Comando Chromium de revisión visual: **2 passed en 3.11 s**. Captura inspeccionada
`p134-p135-review/rack-readable.png` en el directorio local de visualizaciones.
Ruff, auditoría regenerada/comprobada, higiene y diff check correctos. Cambio
visual JS sin nuevos textos, formatos, comandos o errores Python. Qt y entrega
siguen pendientes; no se compilan instaladores ni se modifican datos personales.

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

Comando Chromium de revisión visual: **3 passed en 4.03 s**. Una página cada vez,
datos temporales. Nuevo recurso bilingüe para +N equipos; idiomas/fallback e
instalador regenerados. Ruff y formato del test correctos; auditoría, catálogos,
catálogo de errores e higiene comprobados. Sin errores Python nuevos, parsers,
formatos, builds, commit, publicación o cambios de datos reales. Qt/instalables
y matriz visual exhaustiva siguen pendientes.

Regresión adicional de interacción tras el nuevo escalado: el primer recorrido
P130/P133 detectó dos cierres prematuros del menú con skins. Un evento scroll
pendiente de llevar la U a pantalla cerraba el menú recién abierto. La escucha
ahora compara la posición de los ancestros capturada al abrirlo: descarta ese
evento antiguo y sigue cerrando ante un desplazamiento posterior real.
Repetición Chromium de tests/test_tray_selector_gui.py y test_rack_unit_menu.py:
**3 passed en 12.66 s**. Se conservan pruebas de creación, alojamiento, traslado,
colisión multi-U, teclado y cancelación en ambas vistas. Auditoría actualizada
tras mover la escucha. Este arreglo también evita perder acceso al contenido
de bandejas situadas fuera del tramo visible inicial del armario.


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

Primera selección: 33 pruebas correctas en 9,15 s con pruebas de visibilidad y
ubicación física. Selección ampliada: 62 correctas y 1 fallo de entorno en
`test_launcher_gui.py::test_wire_browser_real_service_interactions`, que exige
`channel="msedge"`; Microsoft Edge no está instalado en `/opt/microsoft/msedge`.
Las pruebas nuevas usan el Chromium instalado y pasan en ES/EN. No se relajan
ni cambian las pruebas antiguas. Sin validación Qt nativa/Windows ni instaladores.

Ruff pasa en los archivos de este ajuste. La comprobación global detectó dos
UP034 en `src/lanctl/apps/ip/interfaces/cli/commands/group.py`, modificado por
otro trabajo concurrente; no se corrige dentro de este ajuste. Se regeneran
idiomas, auditoría, errores y referencia web y se comprueban referencias e higiene.
Los proyectos personales modificados se mantienen fuera de Git.

## P127 urgente — asignación de grupos a elementos sin MAC (12/11/2026)

Elegida por prioridad alta y reproducción concreta. Se localizan tres bloqueos:
GroupDatabase.add/remove/edit_device_fields rechazaban elementos sin MAC;
checkboxes GUI quedaban deshabilitados y Crear y añadir solo asignaba si había
MAC. El alta manual permite elementos sin MAC, por lo que ese recorrido fallaba.

Corrección: Group conserva members por MAC y admite member_ids como atributo
aditivo (JSON memberIds + membershipSchemaVersion=1, solo si hay IDs). Los
registros antiguos conservan su serialización. Se valida la versión y lista
sin inventar códigos o reutilizar IDs públicos. Añadir, quitar, editar por CLI
y eliminar dispositivo mantienen ambos lados de la transacción de grupos y
la identidad estable; no se mezclan dispositivos por compartir MAC vacía.
CLI cuenta y muestra miembros sin MAC. GUI habilita grupos editables también
sin MAC y Crear y añadir aplica efectivamente la pertenencia.

VLF mantiene group_members y añade group_member_ids_v1 opcional para conservar
el tipo de pertenencia al reconstruir el workspace. La primera prueba completa
GUI pasó la asignación, pero detectó verificación fallida al guardar: el lector
anterior descartaba miembros sin MAC. Se corrigió lector/escritor y se repitió
el recorrido completo correctamente. No se omite ni rebaja la verificación de
integridad del guardado. Compatibilidad documentada en docs/VLF.md; versiones
anteriores no garantizan roundtrip de la extensión nueva.

`LANCTL_GUI_BROWSER_TESTS=1 LANCTL_CHROMIUM_EXECUTABLE=/home/victor/.cache/ms-playwright/chromium_headless_shell-1234/chrome-headless-shell-linux64/chrome-headless-shell
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout --kill-after=5s 45s .venv/bin/python
-m pytest -q tests/test_groups_without_mac.py`: **2 passed en 2.05 s**.
Servicio: dos manuales sin MAC, agregar/quitar, CLI edit_device_fields, borrar,
y compatibilidad MAC existente. Navegador: checkbox habilitado, marcar grupo,
Crear y añadir, otro dispositivo intacto, guardar y reabrir VLF con pertenencia
por ID conservada. Solo datos temporales.

`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout --kill-after=5s 45s .venv/bin/python
-m pytest -q tests/test_vlf.py tests/test_file_transaction.py tests/test_desktop_gui.py
 tests/test_project_sync.py`: **46 passed, 1 skipped en 2.72 s**.
Tras optimizar la consulta de IDs del escritor y validar la versión incluso
si memberIds está ausente: test_groups_without_mac + test_vlf, **6 passed,
1 skipped en 0.25 s** (navegador ya ejecutado por separado).

Ruff check/formato correctos; catálogo de errores regenerado/comprobado (1843
puntos del árbol), auditoría regenerada/comprobada, referencias CLI/web, higiene
y diff check correctos. Sin nuevos textos; validación utiliza la traducción
existente de registro de grupo inválido. No cambian parsers/comandos ni IDs
públicos; extensión persistente opcional y versionada documentada. Pendientes
Qt/instalables y otros posibles casos de P127. Sin builds, commits, publicación
o modificación de proyectos personales.

## P137 — distribución por niveles de la pizarra LANWIRE (12/11/2026)

El botón Reorganizar ya existía, pero physicalPack empleaba iteraciones de
fuerzas con comparaciones cuadráticas por componente. Se sustituye por una
heurística determinista: componentes conexos, BFS con prioridad a entrada
externa/router, ocho barridos alternos de ordenación baricéntrica entre niveles,
tarjetas con dimensiones reales y márgenes, empaquetado separado de componentes.
Se mantiene el agrupado CPD/rack de wireLayout y las posiciones guardadas;
solo se sustituyen por elección explícita con Reorganizar. Sin cambios de
inventario ni nuevas dependencias/servicios. No se promete óptimo global.

La memoria del algoritmo es proporcional a nodos/enlaces; los barridos son
fijos, sin repulsión de todas las parejas ni simulación sin límite. Se ordenan
vecinos antes de sumar rangos para que el orden de los enlaces no cambie el
resultado por precisión de coma flotante: el primer test de 1.000 nodos detectó
esa diferencia y se corrigió antes de aceptar la regresión.

Nuevo tests/physical_layout.cjs ejecuta la función real en Node aislado: tamaños
variables, componentes, autoenlace/enlace externo ignorados, ciclo, grafo vacío,
1.000 nodos, orden de entradas invertido, ausencia de solapamientos e inputs
intactos. Caso de ramas con etiquetas invertidas comprueba su orden coherente
con sus padres. Presupuesto de fixture <5 s; proceso acotado a 15 s.

Nuevo test de navegador: API real y router/switch/tres PCs/cables temporales.
Posición manual sobrevive al render; pulsar Reorganizar la sustituye. Comprueba
no solapamiento de tarjetas y bytes IDF intactos. Captura inspeccionada:
`/home/victor/.codex/visualizations/2026/10/26/01a179f3-7a70-7b10-a0ff-144f36e2966d/p137-layout/diagram.png`.

`LANCTL_GUI_BROWSER_TESTS=1 LANCTL_CHROMIUM_EXECUTABLE=/home/victor/.cache/ms-playwright/chromium_headless_shell-1234/chrome-headless-shell-linux64/chrome-headless-shell
LANCTL_LAYOUT_REVIEW_DIR=<directorio de artefactos>
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout --kill-after=5s 45s .venv/bin/python
-m pytest -q tests/test_physical_layout.py`: **2 passed en 1.46 s**.
Ruff/formato del test, auditoría regenerada/comprobada, catálogo vigente (sin
cambios de errores Python), higiene y diff check correctos. Sin nuevos textos,
parsers, IDs públicos o formatos persistentes. No se ejecuta suite completa.

Límites: cruces en ciclos/aristas del mismo nivel y topologías con muchos enlaces
pueden permanecer; no hay garantía de óptimo. Los 1.000 nodos son prueba de cálculo,
no certificación de dibujar 1.000 tarjetas DOM ni de Qt. Pendientes topologías
reales, Qt/instalables y entrega. Sin datos personales, builds o publicación.

## P138 — persistencia JSON de pizarra por proyecto (12/11/2026)

Antes, wireSavePositions solo escribía localStorage y no viajaba con el proyecto.
Se añade diagramLayouts opcional/versionado al JSON físico existente (entrada
VLF devices/physical.json), con posiciones y cámara por nivel/rack/CPD. Se
reutilizan serialización, fingerprint, transacciones y política de guardado del
inventario físico; no se añade un archivo externo ni rutas personales al VLF.
El valor no modifica registros, puertos, enlaces o ubicación física.

Servicio save_diagram y RPC wire_diagram validan estructura/tamaño/números,
revisión por vista y contexto del envelope existente. Web exige system.configure;
la GUI no intenta persistencia para clientes sin esa acción autorizada.
Sin proyecto mantiene almacenamiento local. Las escrituras GUI se agrupan
200 ms por vista y se serializan; guardar/cambiar/cerrar espera la cola. Se
captura contexto original para rechazar trabajos del proyecto anterior. Fallos
se muestran con ID/detalles de origen y no se consideran guardados. La carga
prioriza JSON del proyecto y recupera cámara, incluso con localStorage vacío.

La primera prueba completa detectó que el contenedor físico recortaba de nuevo
las posiciones cargadas al área del layout automático. Se sustituye el recorte
por expansión del contenedor visual alrededor de sus nodos, sin cambiar el
rack real. Se evita también el auto-fit inicial que sobrescribía cámara guardada.

Pruebas tests/test_project_diagram.py: guardar/restaurar dos vistas, conflicto
sin modificación de archivo, NaN rechazado, guardado/reapertura VLF; navegador
nuevo y localStorage vacío recupera coordenadas y zoom después de usar la acción
GUI Guardar proyecto, que drena una actualización pendiente. Junto a algoritmo
y diagrama real tests/test_physical_layout.py: **4 passed en 3.02 s**.

Regresiones acotadas: test_launcher_gui, test_project_sync,
 test_physical_project_persistence, test_lan_web_suite, test_project_diagram:
**62 passed, 3 skipped en 6.79 s**. Anterior selección de persistencia/web/layout:
**25 passed, 1 skipped en 3.92 s**. Los tests de navegador se ejecutan aparte
con LANCTL_GUI_BROWSER_TESTS=1 y el Chromium ya instalado, sin descargar runtimes.

Dos recursos bilingües nuevos. Idiomas/fallback e instalador regenerados;
2616 claves por idioma. Ruff check/formato, catálogo de errores regenerado y
--check (1852 puntos), auditoría regenerada/comprobada, referencias CLI/web,
higiene y diff check correctos. Referencia web estaba obsoleta: regenerada.
Sin cambios de parsers o IDs públicos; RPC y metadato son aditivos/versionados.

Pendiente Qt/instalables, entrega y matriz exhaustiva de varias ventanas/permisos
vistas. Conflicto obliga a recargar antes de sobrescribir; no se fusionan dos
arrastres concurrentes del mismo nodo. Sin datos personales, builds, commit,
push o publicación. No se declara distribuido por incorporar las fuentes.


## P139 — áreas RACK/CPD redimensionables (12/11/2026)

Se añaden cuatro tiradores a las áreas verdes de LANWIRE y un algoritmo puro
que propaga colisiones en la dirección de ampliación con 40 unidades de margen.
Se desplazan áreas vecinas y todos sus nodos conjuntamente; los propios quedan
fijos y la reducción no recorta su contenido. No hay redistribución inversa al
reducir. Fuera de la franja de colisión no se desplazan bloques. Flechas ajustan
20 unidades y Mayús 80; Escape, pérdida de foco y cancelación restauran el estado
anterior. Los listeners se liberan y las actualizaciones se limitan por frame.
Los cambios de contexto interrumpen el arrastre sin aplicarlo al proyecto nuevo.

Persistencia: regions opcional en cada vista de diagramLayouts (P138), máximos
512 áreas, números finitos y dimensiones positivas. Comparte escritura atómica,
control de revisión y contexto existentes. Reorganizar borra tamaños manuales.
Sin IDs públicos nuevos ni cambios de comandos/permisos. Inventario y ubicación
física permanecen intactos en la prueba del flujo GUI. Documentado en VLF.md.

Comprobaciones Linux, Python .venv, un navegador secuencial y timeout 45 segundos:

- LANCTL_GUI_BROWSER_TESTS=1, LANCTL_CHROMIUM_EXECUTABLE apuntando al Chromium
  headless disponible, PYTEST_DISABLE_PLUGIN_AUTOLOAD=1; pytest -q
  tests/test_project_diagram.py tests/test_physical_layout.py: **8 passed, 5.09s**.
  Algoritmo: cuatro direcciones, cascada, contenido propio fijo, límites de
  reducción, inmutabilidad y bloques ajenos a la franja sin cambios. Navegador:
  arrastre real, Escape, teclado, Guardar real y reapertura en navegador sin
  localStorage; recupera áreas/posiciones exactas. Tres casos de geometría
  inválida se rechazan sin cambiar bytes del inventario. Persistencia VLF previa
  sin regions sigue funcionando.
- pytest -q tests/test_physical_project_persistence.py tests/test_lan_web_suite.py:
  **24 passed, 3.82s**.
- Captura inspeccionada: resize-regions.png en el directorio externo p137-layout;
  ambos bloques visibles, tiradores accesibles y separación conservada.
- Ruff check y format --check sobre diagram_layout.py, ui_messages_gui.py y
  test_project_diagram.py: correctos. Catálogos bilingües: 2621 claves por idioma;
  generación y comprobación de recursos de instalador, auditoría de idiomas,
  catálogo de errores (1854 puntos), referencias CLI/web e higiene: correctos.
  git diff --check correcto. Sin cambios de CLI/TUI que requieran completados.
- Durante desarrollo: el primer test puro falló porque el contexto vm de Node
  no exponía structuredClone; se corrigió la fixture y pasó. La primera auditoría
  detectó la construcción dinámica de una clave de dirección; se sustituyó por
  claves explícitas y se regeneró/comprobó la auditoría. No se ocultan fallos.

Pendiente: recorrido Qt nativo, CPD real grande, plataformas e instalables.
Comparte algoritmo rack/CPD pero el recorrido automatizado de resize fue con dos
racks. No se han compilado ni publicado instaladores, hecho commit o push,
modificado proyectos personales ni cerrado P139 como entrega certificada.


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

Pruebas Linux secuenciales con un Chromium headless y proyectos temporales:
LANCTL_GUI_BROWSER_TESTS=1, LANCTL_CHROMIUM_EXECUTABLE disponible,
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, timeout 45s, pytest -q
 tests/test_provider_fiber_entry.py tests/test_project_diagram.py
 tests/test_physical_layout.py: **13 passed en 9.65s**. Recorridos ES/EN comprueban
creación/conexión, ausencia de solape inicial, vista general con puerto visible,
rechazo atómico de asignación al rack/interior y exterior y reapertura VLF.
Tras añadir caso explícito de posición heredada solapada, pytest -q
 tests/test_provider_fiber_entry.py: **5 passed en 4.59s**. Capturas ES/EN en
provider-review (directorio externo de visualizaciones), inspeccionada ES.
Ruff check y format --check de Python afectado correctos. Recursos bilingües e
instalador regenerados/comprobados, auditoría regenerada/comprobada, catálogo
regenerado/comprobado (1854 puntos), referencias CLI/web e higiene correctos;
git diff --check correcto. Sin comandos nuevos ni cambio de IDs públicos.
Pendiente Qt/instalables; no se compila, publica ni cambia ningún proyecto real.

## P140 — panel Raspberry Pi 1U, capacidad cinco — 12/11/2026

Nuevo tipo físico aditivo `rack.raspberry-pi-panel` con alojamiento compatible
`location.tray`, capacidad fija en Core y altura 1U. Sin nuevos IDs públicos
ni renumeración o migración de datos. Validación al añadir, editar ubicación,
guardar apariencia y modificar un contenedor poblado. La GUI lo ofrece en
LANRACK, fija la altura, muestra capacidad y reutiliza crear/alojar/retirar.
Frente con cinco huecos y ocupación; no crea puertos de red en el soporte.

`.venv/bin/python -m pytest -q tests/test_raspberry_pi_panel.py
 tests/test_physical_placement.py tests/test_rack_skins.py
 tests/test_inventory_visibility.py --tb=short`: **34 passed, 5 skipped en 2.19 s**.
Capacidad cinco, rechazo atómico del sexto por API y base directa, idempotencia
del hijo ya alojado, movimiento, retirada/reutilización de plaza, guardar y
reabrir VLF, rechazo de 2U incluso sin rack, no anidación y bloqueo de borrado
poblado. Las bandejas normales siguen admitiendo seis o más equipos.
Los fallos iniciales fueron en el helper de prueba (argumento rack duplicado y
renombrado incompleto); se corrigió sin cambiar las validaciones del producto.

Generados bilingües, catálogo de errores, auditoría, sintaxis JS, Ruff/formato,
referencias CLI/web e higiene comprobados. Node ejecuta el renderizador real y
comprueba cinco alojamientos, ocupación 0/3/5 y ausencia de conectores ficticios.
Revisión visual del SVG en navegador; no sustituye a un recorrido Qt nativo ni
a Windows/instaladores. No se ejecuta la suite completa ni se despliega en RPi,
crea un panel en MyHome1 o altera proyectos personales.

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

Pruebas seleccionadas de panel, ubicación, visibilidad y launchers: **54 passed,
2 skipped en 3.31 s**. Verifican creación, normalización, conservación de IDF,
capacidad, persistencia/reapertura del puerto, cable a un switch en LANWIRE,
conservación de ETH0 y su enlace, y rechazo atómico de varios puertos o fibra.
Node verifica 0/3/5 conectores para 0/3/5 ocupantes usando el renderizador real.
No había paneles Raspberry Pi en MyHome1 al revisar; no se migran datos reales.
No se han probado Qt nativo, Windows ni nuevos instaladores.

Selección ampliada final, incluyendo el almacenamiento IDF:
`tests/test_raspberry_pi_panel.py tests/test_physical_placement.py
 tests/test_inventory_visibility.py tests/test_launcher_gui.py
 tests/test_physical_idf_database.py`: **80 passed, 2 skipped,
5 subtests passed en 5.15 s**. Formato, idiomas, errores, referencias e higiene
correctos. No se ejecuta la suite completa.
