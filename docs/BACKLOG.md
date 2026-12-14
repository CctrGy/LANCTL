# Trabajo pendiente de LANCTL

## Seguimiento de fallos de CI — 14/12/2026

Revisión de ejecuciones del 12–13/12. Los fallos siguientes son históricos
observados en logs, no regresiones confirmadas en la revisión actual.
La última CI de main ([49049411710](https://github.com/CctrGy/LANCTL/actions/runs/49049411710))
y la última CI de la rama beta.5 ([49134836287](https://github.com/CctrGy/LANCTL/actions/runs/49134836287))
terminaron correctamente. Mantener estas tareas como verificación, no como
afirmación de que el producto sigue fallando. Prioridades propuestas por impacto.

- [ ] **P142 · Alta · Verificación de limpieza del runtime de plugins.**
  Windows Python 3.10: `tests/test_plugin_process_runtime.py::test_runtime_failure_never_reports_cleanup_success_or_allows_new_generation`
  (línea 345), AssertionError: assert not True. Reproducir el fallo de
  terminación simulado; comprobar que no se confirma limpieza ni se permite
  una nueva generación prematuramente. Evidencia: [job 151130728755](https://github.com/CctrGy/LANCTL/actions/runs/49130023686/job/151130728755).
  CI posterior de beta.5 verde; verificar integración en main y repetibilidad.

- [ ] **P143 · Alta · Verificación de temporizador de sesión física.**
  Windows Python 3.10 en main: `tests/test_physical_console_session.py::test_timer_retries_and_shuts_down_with_session`
  (línea 232), assert False tras simular fallo temporal de disco.
  Comprobar reintentos, persistencia y cierre del temporizador sin carreras.
  [Job 150865803115](https://github.com/CctrGy/LANCTL/actions/runs/49046721192/job/150865803115).
  CI posterior de main verde; comprobar estabilidad con repeticiones.

- [ ] **P144 · Alta · Verificación de bloqueo transaccional de importación.**
  `tests/test_persistence.py::test_import_acquires_all_targets_before_snapshot`
  (línea 218), lista de locks observada distinta de la esperada
  (transaction.lock frente a z.json.lock). Revisar contrato y orden de locks,
  snapshot y concurrencia; no eliminar protecciones para satisfacer el test.
  [Job 150866677785](https://github.com/CctrGy/LANCTL/actions/runs/49046944113/job/150866677785)
  en rama Dependabot; confirmar estado al integrar la actualización.

- [ ] **P145 · Alta · Verificación del desinstalador Windows.**
  `tests/test_online_installers.py::test_windows_uninstall_preserves_native_exit_code[0]`
  y variante [7], excepción en install.ps1:85 en Python 3.10/3.11.
  Comprobar propagación de ambos códigos nativos y conservación de datos;
  coordinar con P72. [Job 150856262886](https://github.com/CctrGy/LANCTL/actions/runs/49043820886/job/150856262886).

- [ ] **P146 · Alta · Verificación de recuperación del servicio remoto.**
  `tests/test_remote_settings_lifecycle.py::test_recovery_after_abrupt_parent_exit[True]`
  y `test_program_write_failure_restores_old_running_endpoint`: proceso remoto
  termina antes de confirmar listener o registrar identidad; recuperación
  pendiente tras fallo simulado de escritura. Verificar restauración del
  endpoint, journal, identidad y recuperación tras salida abrupta en Windows.
  [Job 150856262886](https://github.com/CctrGy/LANCTL/actions/runs/49043820886/job/150856262886)
  y [job 150851504706](https://github.com/CctrGy/LANCTL/actions/runs/49042336931/job/150851504706).

- [ ] **P147 · Alta · Verificación de migración de datos interrumpida.**
  `tests/test_data_migration.py::DataMigrationTests::test_interrupted_copy_does_not_import_the_source_completion_marker`
  (línea 33), OSError esperado no lanzado en Windows 3.10/3.11.
  Verificar que una copia interrumpida no importa el marcador de finalización,
  conserva los datos y permite reintento. [Job 150843252782](https://github.com/CctrGy/LANCTL/actions/runs/49039784639/job/150843252782).

- [ ] **P148 · Media · Verificación de accesos directos Linux en CI.**
  `tests/test_shortcuts.py::test_gio_preserves_special_executable_path`
  (línea 157), GLib.GError: Unable to find terminal required for application.
  Revisar dependencia de terminal del runner y preservar rutas especiales;
  distinguir fallo de entorno de defecto del launcher.
  [Job 150843292895](https://github.com/CctrGy/LANCTL/actions/runs/49039784646/job/150843292895).

- [ ] **P149 · Media · Verificación de ShellCheck en empaquetado.**
  SC2034: ARCH appears unused, bloquea validación del build Linux.
  No es un fallo pytest. Revisar uso/exportación de ARCH y comprobar ShellCheck
  de los scripts de instalación y empaquetado sin silenciar avisos injustificadamente.
  [Job 150847774196](https://github.com/CctrGy/LANCTL/actions/runs/49041188501/job/150847774196).

Criterio transversal: revisar correcciones ya incorporadas, ejecutar regresiones
en plataformas afectadas y adjuntar evidencia en BACKLOG-VERIFICATION.md antes
de cerrar. No se han ejecutado pruebas nuevas en esta revisión documental.

## Escaneo automático al arrancar LANIP — 15/11/2026

- [ ] **P141 · Media · Desarrollo pendiente.**
  Añadir una preferencia booleana de LANIP para controlar el escaneo de red al
  abrir su interfaz interactiva. Con `true`, iniciar un escaneo al arrancar;
  con `false` o si la preferencia no existe, abrir la interfaz sin escanear.
  La opción no afecta al escaneo manual ni a la solicitud de primer escaneo
  del instalador (P47). Las invocaciones de comandos, ayuda y versión no
  disparan el escaneo automático.

## Revisión de estado — 12/11/2026

**57 entradas abiertas:** 53 P, tres REF y una revisión visual sin ID. Incluyen
P40/P42 como dos seguimientos de una misma incidencia; los contadores son de
entradas de la lista, no de funcionalidades independientes. No se cierra ninguna
casilla solo por esta revisión.

- **Fuentes implementadas; validación/entrega pendiente (21):** P140, P139, P138, P137, P127, P132, P130, P128, P124, P123, P122, P106,
  P105, P104, P102, P88, P85, P75, P73, P70 y P48.
- **Implementación parcial o integración/alcance pendiente (14):** P136, P133, P134, P119, P118,
  P100, P98, P99, P94, P90, P34, P47, P71 y P72.
- **Desarrollo/migración pendiente (11):** P135, P126, P125, P121, P120, P117, P116, P50,
  REF-P34-migration, REF-P47-interface y REF-P50-session.
- **Investigación pendiente (4):** P131, P129, P114 (con mitigación) y P97.
- **Validación transversal (3):** P115, P32 y revisión visual nativa sin ID.
- **Decisión pendiente (2):** P95 y P92.
- **Validación especial de firma autorizada (2):** P40/P42.

## Panel Raspberry Pi rackmount de cinco equipos — 12/11/2026

- [ ] **P140 · Media · Implementado en fuentes; recorrido nativo y entrega pendientes.**
  Nuevo tipo físico `rack.raspberry-pi-panel`, visible en LANRACK: altura fija
  de 1U y máximo cinco equipos alojados, reutilizando las referencias de
  alojamiento de bandejas. El sexto se rechaza en el límite de almacenamiento,
  también ante llamadas directas. No se anidan bandejas o paneles dentro de él.
  Se pueden añadir equipos existentes o crear dentro, liberar plazas y mover
  el panel conservando los IDF y la ubicación efectiva de sus hijos. No puede
  eliminarse poblado ni reducirse/ampliarse su altura desde otra interfaz.
  Frente de cinco alojamientos, con ocupación visual, contador y selección del
  tipo en el alta. Prefijo sugerido RP, sin renumerar elementos existentes.
  Cada equipo alojado dispone de exactamente un RJ45 real; el alta Raspberry
  Pi crea LAN1 y el almacenamiento completa registros genéricos sin puertos.
  Se conservan nombres de puertos y enlaces existentes compatibles; se rechazan
  equipos con varios puertos/fibra, sin recortarlos. El soporte no tiene RJ45
  propios y la skin dibuja un conector por placa realmente configurada.
  Pruebas de capacidad, persistencia VLF, invariantes y bandejas ordinarias
  registradas en `BACKLOG-VERIFICATION.md`. No se crean instancias en MyHome1.

## Redimensionado de áreas RACK/CPD en LANWIRE — 12/11/2026


## Accesorios sin conexiones visibles solo en LANRACK — 12/11/2026


## Cabecera IDF común para accesorios físicos del rack — 11/11/2026

- [ ] **P135 · Media · Pendiente de diseño e implementación.** Crear una
  cabecera/prefijo IDF común para los elementos físicos descritos por el usuario
  como puramente estéticos: **peines, tapas ciegas, organizadores y paneles de
  ventilación**, para que pertenezcan a un mismo grupo organizativo.
  Definir el prefijo concreto sin colisionar con los existentes y conservar
  un subtipo que distinga cada accesorio. Cada elemento debe mantener un IDF
  único, aunque comparta cabecera con los demás; no utilizar un mismo ID
  para varios accesorios ni confundir esta familia con los grupos de red.
  **Criterios de aceptación:** alta y clasificación coherentes en LANRACK y
  LANWIRE; agrupación reconocible en listados/selectores y representación
  propia según subtipo. Conservar posición y altura en U, validación de
  ocupación, edición, traslado y guardado/reapertura. No inventar interfaces
  de red o conexiones para accesorios que no las tienen. Revisar los elementos
  existentes y definir una transición compatible sin renumerar ni reutilizar
  identificadores publicados. Nombres y etiquetas bilingües según P100;
  coordinar catálogo y skins con P130/P134.
  **Revisión estética 12/11:** hoja comparativa con propuestas vectoriales
  diferenciadas para peine, tapa ciega, organizador y panel de ventilación,
  inspeccionada a 1440 y 980 px. La tapa ciega existente deja de dibujar una
  ranura que la confundía con otro accesorio. Peine/organizador/ventilación son
  propuestas visuales de revisión en ese primer paso. Posteriormente, por
  petición del usuario, los tres frentes se integran en el renderizador,
  selector y catálogo de skins de los tipos físicos existentes; las altas
  nuevas reciben el frente correspondiente. Se conservan frentes explícitos
  ya guardados. Prefijo IDF común y transición de P135 siguen pendientes;
  no se renumeran elementos ni se declara cerrado P135.

## Skins de elementos rackmount y representación del switch — 11/11/2026


## Dispositivos pequeños ausentes al alojarlos en bandejas — 11/11/2026


## Tomas eléctricas y apariencia de PDU — 10/11/2026


## Revisión de controles de edición por launcher — 10/11/2026


## Menú contextual por unidad del rack virtual — 10/11/2026


  **Selector de perfiles y montaje — 10/11:** tipo Switch separado del
  desplegable de configuración de puertos. Perfiles rackmount de 12/16/24/48
  RJ45 y combinaciones 12+2, 16+2, 24+2/4 y 48+2/4/6/8 RJ45+SFP; sobremesa
  de 5/6/8 RJ45 fuera del alta directa por U. Los perfiles nuevos crean puertos
  reales, no solo frentes visuales. Routers genéricos, OTG y switches pequeños
  no se ofrecen al crear/asignar directamente en U; el almacenamiento rechaza
  ese montaje y permite alojarlos en bandejas. Conserva perfiles históricos y
  datos existentes sin recolocación automática. Detalle y pruebas en
  `BACKLOG-VERIFICATION.md`; pendiente validación nativa/instalables.

  **Ampliación expresa del selector — 10/11:** para Switch, dos desplegables
  dependientes Tipo de puertos/Cantidad. Selección exacta: RJ45 5/8/16/24/48;
  cada una combinada con 2/4/6 SFP; solo SFP 4/8/12/16/24/48. Total 26 perfiles.
  Se conservan los perfiles previos por compatibilidad y el filtro de montaje
  directo. Soporte de 48 SFP en datos y frontal, sin crear puertos ficticios.
  Verificación: 46 pruebas específicas/navegador y 97 relacionadas correctas
  (5 omitidas), con límites nativos documentados.

  **Distribución ajustada a la referencia visual — 10/11:** los dos controles
  de Switch pasan a ser cantidades RJ45/SFP, en una misma fila, izquierda/derecha.
  El valor 0 permite seleccionar un solo medio; no se ofrece 0+0. Se conserva
  la matriz de 26 combinaciones y el filtro de montaje directo. Sustituye la
  presentación anterior Tipo de puertos/Cantidad sin cambiar los perfiles.

## Acciones de detalle y edición en LANWIRE — 10/11/2026

- [ ] **P129 · Media · Pendiente de reproducción y corrección.** El usuario
  observa los botones **«Ver detalles»** y **«Edit»** en LANWIRE; aparentemente
  ambos abren los mismos datos del elemento. Reproducir sus recorridos para
  determinar si existe una diferencia real de consulta/edición o una duplicidad.
  Si tienen la misma función, unificar la acción; si son distintas, diferenciar
  claramente la consulta de la edición, con controles y permisos coherentes.
  Corregir «Edit» sin traducir utilizando los recursos de idioma existentes y
  verificar ambas etiquetas y los textos dinámicos en español e inglés.
  **Criterio de cierre:** acciones sin ambigüedad ni duplicación innecesaria;
  selección del elemento correcta, cancelación sin cambios y edición persistente
  cuando corresponda. Relacionar con P100/P94 para idiomas/diseño y con P128
  para el guardado del launcher, sin confundir abrir datos con guardarlos.

## Botón Guardar ausente en LANRACK y LANWIRE — 10/11/2026


## Ajustar el ancho de columnas en listas configurables — 09/11/2026


## Navegación común de la web LAN — 08/11/2026


## Cierre inesperado al navegar por LANIP TUI — 04/11/2026

- [ ] **P122 · Alta · Corregido en fuentes; pendiente comprobación del instalable
  del usuario.** Reproducido en un pseudoterminal POSIX: `TextIOWrapper.read(1)`
  precargaba el resto de una flecha; `select` no veía ya bytes en el descriptor,
  el lector devolvía `ESC` y `_begin_close` cerraba el inventario normalmente,
  sin excepción ni código de error visible. También se interpretaban como Esc
  secuencias no reconocidas o incompletas. Esto explica un cierre al navegar
  en Linux; el usuario no ha confirmado aún plataforma ni versión instalada.
  `tui/keyboard.py` lee caracteres sin precarga, conserva Unicode y consume las
  secuencias CSI/SS3 completas; una secuencia desconocida no solicita el cierre.
  Esc explícito conserva su función. No se añade soporte general de ratón.
  **Verificación:** regresiones con PTY real para flechas consecutivas, páginas,
  Unicode, secuencias incompletas/reportes no admitidos y Esc; recorrido del
  bucle TUI con 40 dispositivos temporales, sin sondeo de red, comprobando scroll,
  permanencia y restauración de terminal al salir. Mantener pruebas previas.
  **Criterio de cierre:** reconstruir/probar el artefacto correspondiente y
  confirmar el caso del usuario; Windows mantiene su lector independiente y
  requiere reproducción propia si el incidente procede de esa plataforma.

## Categoría especial: validación de firma y distribución — P40/P42

Por indicación del usuario, P40/P42 se clasifican como **validación especial
pendiente de firma autorizada**, separada de las tareas de implementación ordinaria.
Ambos IDs corresponden a la misma incidencia y permanecen abiertos.

- **Dependencia externa:** identidad del editor oficial, clave Ed25519 bajo su
  custodia y autorización para firmar los cuatro plugins `trusted` del catálogo.
- **Validación de cierre:** paquetes oficiales firmados y verificados, incorporados
  a la distribución; instalación y activación reales, persistencia tras reinicio
  y rechazo de paquetes alterados o editores revocados. Comprobar la distinción
  entre firma válida, confianza del editor y permisos concedidos.
- No crear una identidad oficial ficticia, conceder confianza automáticamente ni
  desactivar comprobaciones para desbloquearlos. Conservar la evidencia y los
  criterios originales de P40/P42 más abajo.

## Orden operativo de continuación — revisión del 05/11/2026

La posición de una tarea nueva en este documento no implica mayor prioridad.
Conservar las condiciones y evidencias originales; una implementación en fuentes
no cierra las verificaciones nativas o de distribución.

2. **P98/P99 conjuntamente:** integrar el entorno provisional compartido,
   guardado a VLF y cierre confirmado del último propietario. Ya existe base
   en servicios; falta conectarla al ciclo real de ventanas sin perder datos.
3. **P71/P72:** cuenta inicial y retirada segura del instalador, conservando
   datos y separando las comprobaciones de fuentes de las de instalables.
4. **P114/REF-P34-migration, REF-P47-interface, P97:** atender integridad,
   disponibilidad y diagnósticos según dependencias y reproducción disponible.
5. **P118/P119/P117/P120:** terminar accesos, preferencia y componentes del
   instalador coordinadamente. P118 tiene implementación parcial; la nueva
   revalidación del 05/11 supera los dos fallos anteriores (102 correctas, una
   omitida por COM Windows). Sigue pendiente la certificación de distribución.
6. **P100/P94, P116/P92 y P121:** idiomas y diseño conservando contratos;
   P92 requiere decisión visual y P121 define una migración todavía pendiente.
   Continuar REF-P50-session/P50 cuando sus dependencias estén resueltas.

P115/P32 son verificación transversal; P40/P42 permanecen en validación especial
por firma autorizada. No rehacer P107/P108/P109/P110/P111/P112 por aparecer
referenciadas en registros históricos: revisar su estado vigente antes de actuar.
La presión de memoria limita la ejecución local; no se deben sustituir controles
nativos por pruebas simuladas para declarar una tarea cerrada.

## Idiomas como paquetes .lang con JSON por launcher — 04/11/2026

- [ ] **P121 · Media · Pendiente de diseño e implementación.** Rediseñar el
  formato de distribución de idiomas para que cada archivo `.lang` sea un
  **contenedor ZIP**, con extensión propia, que agrupe los textos de los
  distintos launchers y sus metadatos. Ejemplo solicitado: `español.lang`
  contiene `lanctl.json`, `lanip.json`, `lanwire.json`, `lanmon.json`,
  `lanrack.json` e `info.json`. Completar la suite con `lanaccess.json` y añadir
  `shared.json` para textos comunes y del Core, evitando duplicarlos entre
  aplicaciones. Inglés y español deben utilizar el mismo formato. Establecer
  ZIP como formato interno; no depender de RAR ni de descompresores externos.

  **Estructura propuesta:**

  ```text
  español.lang (ZIP)
  ├── info.json
  ├── shared.json
  ├── lanctl.json
  ├── lanip.json
  ├── lanwire.json
  ├── lanmon.json
  ├── lanrack.json
  └── lanaccess.json
  ```


  **Carga y almacenamiento:** leer los miembros del ZIP sin extracción
  permanente y cargar los recursos compartidos y del launcher necesario.
  Mantener un único paquete por idioma para instalar, exportar y actualizar.
  Separar los paquetes oficiales de solo lectura de idiomas/personalizaciones
  del usuario. Documentar precedencias entre personalización, catálogo oficial,
  idioma base e inglés de respaldo, y el aviso mínimo si no se pueden cargar
  recursos. No confundir idioma predeterminado, seleccionado y de respaldo.

  **Revisión del empaquetado:** coordinar con el análisis de
  `LANG.md` la reducción de catálogos completos repetidos en
  cada ejecutable y del fallback web, preservando arranque sin conexión,
  diagnósticos canónicos, validación de parámetros y compatibilidad de etiquetas
  antiguas. Empaquetar JSON en ZIP por sí solo no elimina las tablas bilingües
  compiladas: definir qué fuentes quedan para generación y cuáles necesita el
  runtime, y medir los cambios sin prometer ahorros no comprobados.

  **Validación y actualización:** comprobar metadatos, compatibilidad, archivos
  declarados, claves y placeholders, duplicados y límites de tamaño/cantidad y
  descompresión. Rechazar rutas fuera del paquete, enlaces y miembros inesperados
  o ambiguos. Definir archivos obligatorios y traducciones parciales; diferenciar
  una clave sin traducción de un paquete corrupto. Validar el conjunto antes de
  reemplazar un idioma y actualizarlo de forma atómica, conservando la versión
  anterior ante fallos y las personalizaciones. Un hash no acredita por sí solo
  la identidad del traductor o la confianza en el paquete.


## Opciones seleccionables en el instalador de terminal — 04/11/2026

- [ ] **P120 · Media · Pendiente de diseño e implementación.** Ampliar el
  instalador de terminal con un asistente interactivo que permita seleccionar
  opciones equivalentes a las del instalador gráfico, aunque la primera entrega
  no incluya todas. Ofrecer menús, casillas y campos manejables con el teclado,
  navegación entre pasos y un resumen con confirmación antes de instalar.


  **Comportamiento:** conservar preferencias al actualizar, aplicar realmente
  las selecciones y permitir cancelar o volver atrás antes de confirmar.
  Solicitar elevación solo para las operaciones necesarias y mantener los datos
  personales con su usuario. Ocultar contraseñas, restaurar la terminal al salir
  o fallar y mostrar errores recuperables con su origen. Mantener recursos de
  idioma separados del código y paridad inglés/español.


## Preferencia de arranque sin argumentos en todos los launchers — 03/11/2026


  **Coordinación:** corregir la clasificación de sesiones antes de crearlas.
  Actualmente LANWIRE, LANRACK y LANACCESS sin argumentos ejecutan TUI pero
  quedan registrados como CLI; el adaptador reconoce el TUI implícito solo
  de LANIP. El modo registrado, los eventos y las capacidades de control deben
  corresponder a la interfaz realmente abierta. Resolver la selección de modo
  en un punto compartido, considerando reentrada desde consolas y sesiones
  existentes sin duplicar sesiones ni aplicar la preferencia a comandos internos.


  **Evidencia de la revisión:** 70 pruebas y 360 subpruebas de
  `tests/test_backlog_startup.py` y `tests/test_interface_preferences.py`
  aprobadas. Las 18 combinaciones de preferencia/launcher se comprobaron en el
  adaptador con dependencias simuladas; esto no certifica ventanas reales ni
  doble clic en instalables. Las consecuencias completas del modo de sesión
  incorrecto quedaron pendientes de evaluación.


## Creación de accesos directos desde LANCTL — 03/11/2026


  **Interfaz propuesta:** acción «Crear acceso directo» dentro del programa,
  con selector de aplicación/launcher, modo de inicio, nombre del acceso,
  argumentos compatibles y selector de carpeta de destino. Mostrar antes de
  crear una vista previa del ejecutable, argumentos, directorio de trabajo,
  icono y archivo de acceso que se generará. Distinguir la carpeta donde se
  guarda el acceso, el ejecutable al que apunta y el directorio de trabajo;
  no deducir de este último un proyecto seleccionado ni cambiar el proyecto
  o la configuración global por crear el acceso.

  **Windows y Linux:** generar accesos nativos `.lnk` en Windows, separando
  destino, argumentos, carpeta de trabajo e icono; usar lanzadores `.desktop`
  en Linux, con argumentos correctamente serializados y comportamiento de
  terminal adecuado. CLI/TUI deben disponer de terminal interactiva y la
  debe abrirse sin una consola adicional. Resolver los mecanismos de ejecución,
  permisos o confianza que exija el escritorio Linux y explicar cualquier paso
  manual necesario, sin prometer un comportamiento idéntico en todos los
  gestores de archivos. No depender de Clink ni del archivo `.lua` para arrancar.

  **Ruta predeterminada y permisos:** resolver la carpeta de los ejecutables
  instalados o portables, no el directorio temporal de extracción ni el directorio
  de trabajo del proceso. Esta ubicación es un valor predeterminado, no una
  garantía de escritura: `Program Files`, `/opt/lanctl` u otras carpetas pueden
  estar protegidas. Si no se puede escribir, informar y permitir elegir una
  carpeta del usuario; no elevar automáticamente ni cambiar permisos del
  directorio de instalación. No sustituir silenciosamente el destino elegido.

  **Integridad y mantenimiento:** validar ejecutable, opciones, nombre y destino;
  tratar rutas con espacios, Unicode, comillas y caracteres especiales según
  cada formato, sin convertir entradas en comandos arbitrarios de shell.
  No incluir contraseñas o tokens en los accesos. Comprobar colisiones y pedir
  confirmación antes de reemplazar un archivo; creación cancelable y sin archivos
  parciales. Definir detección y reparación de accesos propios cuando una
  actualización o traslado portable cambie las rutas, sin modificar accesos
  ajenos ni asumir que un acceso siempre seguirá siendo válido al moverlo.
  No generar un `run.log` adicional para estos arranques.


  **Revalidación limitada 04/11/2026:** tras conectar Windows, 61 pruebas
  Python de servicio/adaptadores pasan; otras 2 comprobaciones con procesos
  externos fallan en esta ejecución. Gio agota 5 s y Node informa de falta de
  memoria bajo un límite heredado de espacio virtual de 192 MiB, seguido de
  timeout. No se retiran pruebas ni se considera verde el conjunto: repetir
  ambas en un entorno con recursos adecuados, sin ese límite para Node.
  Los pases históricos anteriores se conservan como históricos, no como prueba
  de que esta revalidación completa haya pasado. RAM disponible al terminar:
  121 MiB, swap llena; no iniciar navegador, builds ni suites amplias.

  **Revalidación actual 05/11/2026:** con unos 3 GiB disponibles y swap vacía,
  los cuatro archivos de pruebas de accesos directos pasan juntos sin límite
  artificial de espacio virtual: **102 correctas, una omitida** (COM Windows).
  Los dos casos fallidos el 04/11 pasan ahora, incluido Gio y el formulario Node.
  Se conserva el fallo histórico y su contexto; ya no es un bloqueo vigente de
  esta selección. No certifica Windows, instalables ni el resto de P118.


## Iconos de archivos de proyectos y plugins — 03/11/2026

- [ ] **P116 · Media · Pendiente de diseño e implementación.** Crear iconos
  propios para archivos de proyecto (`.vlf`) y paquetes de plugins (`.lcp`),
  coherentes con la identidad visual de LANCTL y diferenciables entre sí.
  Conservar legibilidad en tamaños pequeños y contraste en fondos claros y
  oscuros; no depender únicamente del color para distinguir los tipos.
  Mantener fuentes vectoriales editables y generar los recursos necesarios
  para Windows y Linux, incluidas resoluciones y escalas habituales.
  Integrarlos en las asociaciones de archivos del instalador: icono de tipo
  de archivo en Windows y tipos MIME/iconos de escritorio en Linux. Revisar
  actualización, cachés y desinstalación sin alterar asociaciones ajenas;
  documentar el alcance en distribuciones portables. El icono de un paquete
  no acredita firma, confianza ni permisos de ejecución.
  **Dependencias y prioridad:** coordinar identidad con P92 e integración con
  P71/P72; ejecutar después de los defectos de integridad y disponibilidad y
  antes de la certificación final de distribución P32/P115. No requiere
  implementar primero el cambio de iconos por tema de P92.
  **Criterio de cierre:** ambos tipos reconocibles en los exploradores de
  Windows y Linux, a distintas escalas y con fondos claros/oscuros; comprobar
  instalación nueva, actualización y retirada de registros propios. Conservar
  el comportamiento vigente de apertura de proyectos e instalación de plugins.

## Auditoría de ingeniería — 03/11/2026


**Objetivo de versión:** resolver los defectos de integridad y disponibilidad
en el camino a 1.0.0, conservando la arquitectura vigente y compatibilidad.
La reconstrucción amplia, cambios incompatibles de datos y reestructuración
general se reservan para el estudio de 2.0 después de alcanzar 1.0.0.
Las extracciones locales compatibles no requieren esperar a esa reconstrucción.

- [x] **P107 · Alta (P1) · AUD-001 · Verificado. Rollback de importación y
  escrituras concurrentes.** En `src/lanctl/core/persistence.py`, adquirir todos
  los bloqueos de destino antes de capturar las instantáneas anteriores;
  prevalidar el contenido completo antes de reemplazar archivos. La reproducción
  intercaló una escritura cooperativa antes del bloqueo y un error posterior:
  el rollback restauró el estado antiguo y perdió la escritura concurrente.
  **Criterio de cierre:** regresión determinista entre procesos que conserve
  el último estado protegido al fallar; comprobar destinos inicialmente ausentes,
  liberación de locks y orden de adquisición. Coordinar con P109.
  **Avance en fuentes (03/11/2026):** snapshots bajo todos los locks,
  prevalidación completa de JSON y hash de los bytes importados. Regresión
  determinista con escritor en otro proceso, rollback de destinos ausentes,
  liberación entre procesos y adquisición ordenada. Las dos regresiones del
  defecto fallan sobre HEAD anterior y pasan con la corrección. Véase
  `BACKLOG-VERIFICATION.md`; no equivale a recuperación durable P109 ni a
  certificación de instalables Windows/Linux.

- [x] **P108 · Alta (P1) · AUD-002 · Verificado. Validación funcional de backups
  y diagnóstico.** `restore_backup` acepta JSON sintácticamente válido sin
  verificar el contrato del almacén: `{}` se restauró como base de dispositivos
  y se diagnosticó válido, aunque `DeviceDatabase.load` exige una lista.
  Leer una única instantánea bajo bloqueo y reutilizar validadores del almacén
  antes de sustituirlo; distinguir validez sintáctica y funcional en diagnóstico.
  **Criterio de cierre:** rechazar tipos, registros y versiones incompatibles
  sin cambiar el destino; cubrir modificación concurrente del backup y formatos
  históricos admitidos. Revisar también los destinos de `import_storage`.
  **Avance en fuentes (03/11/2026):** restauración de una única instantánea
  bajo bloqueo; validadores compartidos de dispositivos/grupos y reutilización
  de los contratos físico, configuración y plugins. Rutas personalizadas
  identificadas por configuración o mapa explícito, sin inferir por el nombre.
  Diagnóstico añade `validation` para separar contrato funcional, sintaxis
  solamente y contenido no comprobado. Importación prevalidada antes de escribir;
  los destinos lógicos nuevos de P111 llevan su contrato. Compatibilidad
  histórica, backup sustituido y bloqueo entre procesos cubiertos. Pendientes
  suite completa limpia y certificación Windows/Linux; detalles en
  `BACKLOG-VERIFICATION.md`.

- [x] **P109 · Alta (P1) · AUD-003 · Verificado. Recuperación durable de
  importaciones múltiples.** `import_storage` reemplaza archivos sucesivamente
  y su rollback depende de capturar una excepción. Una terminación abrupta
  después del primer reemplazo dejó dispositivos y grupos de generaciones
  distintas, sin journal de recuperación. Añadir transacción durable y
  recuperación antes de exponer los almacenes, aprovechando el patrón existente
  de dispositivos/grupos; evaluar alternativas antes de elegir el formato.
  **Criterio de cierre:** interrupciones reales en cada etapa, incluida la
  recuperación, producen una generación coherente tras reiniciar; preservar
  backups, hacer la recuperación idempotente y diagnosticar fallos de rollback.
  **Avance en fuentes (03/11/2026, segunda tanda):** journal versionado,
  snapshots con checksum, marcadores por destino y confirmación durable antes
  de limpiar. Recuperación en lectores y bloqueos compartidos, incluidos
  workspaces externos; convivencia con el journal devices/groups y rechazo
  de lecturas de proyecto que intenten saltarse una recuperación fallida.
  Probadas terminaciones reales al publicar journal/marcadores, sustituir
  archivos, confirmar, limpiar y recuperar; rollback repetible y conservación
  de evidencia si falla. Primera matriz: 306 pruebas y 595 subpruebas correctas.
  Suite general final: 1.761 pruebas y 1.008 subpruebas correctas, 94 omitidas
  y un aviso de hilo en plugins; no cierra P114. P107/P108/P109/P111 se marcan
  corregidas en fuentes y verificadas en Linux; sigue pendiente la certificación
  de distribución/Windows P32/P115. Ver `BACKLOG-VERIFICATION.md`.
  P110 es la siguiente implementación prioritaria.

- [x] **P110 · Alta (P1) · AUD-004 · Corregido en fuentes. Plazos y cierre de checks del
  monitor.** En `apps/monitor/scheduler.py`, el timeout es un argumento del
  handler y `shutdown(wait=True)` espera las tareas iniciadas. Un handler que
  ignoraba 50 ms seguía activo tras 150 ms y bloqueaba el cierre hasta liberarlo.
  Definir cancelación cooperativa, presupuesto temporal y tratamiento de
  resultados tardíos; usar procesos cancelables solo cuando haga falta una
  terminación forzosa. No presentar `wait=False` como terminación del trabajo.
  **Criterio de cierre:** handlers lentos/no cooperativos, pool saturado,
  cancelación y parada tienen comportamiento documentado y comprobado; una
  tarea antigua no escribe resultados sobre una sesión cerrada o distinta.
  **Preparación técnica (03/11/2026):** `_run_check` escribe métricas e
  incidencias dentro del propio handler; `_check_failed` usa la sesión mutable
  actual. Por tanto, descartar únicamente el resultado del Future no impide
  escrituras tardías ni mezcla de sesiones. Separar medición de persistencia,
  capturar generación/sesión y comprobarlas bajo la misma exclusión que la
  escritura; invalidar antes de drenar. Incluir descubrimiento y mantenimiento,
  que también producen efectos. Definir presupuesto monotónico desde la cola,
  señal cooperativa y estado explícito de cierre pendiente para handlers
  heredados; no olvidar hilos vivos ni anunciar cierre completo sin confirmarlo.
  El aislamiento cancelable debe ejecutarse en la frontera de medición, no
  intentando serializar el servicio completo con sus conexiones y locks.
  Revisar también el permiso del pool ante fallo/concurrencia de `submit` y
  `close`. Esta revisión inicial no cambió la ejecución de checks.
  **Avance parcial posterior (03/11/2026):** admisión del pool protegida frente
  a cierre concurrente y devolución de capacidad si el ejecutor rechaza el
  envío. Los callbacks se registran fuera del lock de admisión y el drenado
  no lo retiene. Tres regresiones nuevas y 33 pruebas relacionadas correctas.
  Este cambio no acota por sí solo handlers activos ni cierra P110: siguen
  pendientes presupuesto temporal, cancelación y aislamiento de efectos tardíos.
  **Segundo avance parcial (03/11/2026, límite 21:45):** callbacks recibidos
  cuando la tarea ya está cancelada, el scheduler detenido o el mismo ID
  sustituido se descartan antes de notificar errores o reprogramar. Se libera
  su marca de ejecución. El callback externo no queda bajo el lock añadido
  para comprobar vigencia. Cuatro regresiones nuevas; 37 pruebas de monitor
  correctas. No cancela un handler activo ni revoca efectos ya iniciados;
  generación de sesión, plazos y drenado siguen pendientes y P110 permanece abierta.
  **Tanda nocturna (04/11/2026):** presupuesto monotónico, invalidación de efectos
  por sesión/generación y cierre pendiente implementados, con verificación parcial
  descrita en BACKLOG-VERIFICATION.md. El hijo de arranque queda ligado al ID
  esperado y no resucita sesiones canceladas ni adopta sustitutas (51 pruebas
  relacionadas correctas). La publicación inicial ahora se ordena por transacción
  frente a la parada y rechaza una sesión cancelada/sustituida antes de crear
  el pool (54 pruebas relacionadas correctas). Queda completar documentación
  y controles del protocolo. Los dueños nuevos anuncian parada cooperativa por
  metadatos; stop/restart evitan SIGTERM y conservan el drenado (56 pruebas
  relacionadas correctas). Contrato y límites documentados en MONITOR.md;
  reinicio comprobado con drenado y timeout sin crear sustituto prematuro.
  Mantenimiento SQLite ahora comprueba presupuesto y vigencia bajo el guard de
  efectos en cada transacción de escritura; descubrimiento resuelve incidencias
  bajo ese guard y emite historia fuera de la transacción. Dos regresiones con
  parada externa en la frontera de escritura conservan datos sin agregar/borrar.
  **Cierre funcional en fuentes (04/11):** 85 pruebas monitor/acceso/instalador
  y 19 de adaptadores/scanner correctas (una omitida). Regresión de parada externa
  antes de resolver incidencias de descubrimiento y publicación de stopping/error
  ordenada bajo transacción. Controles de idiomas, errores, referencias, Ruff,
  formato, higiene y diff correctos. Contrato y límites en MONITOR.md.
  La suite general interrumpida por presión de memoria no certifica estos cambios;
  se verifican grupos pequeños secuenciales. Certificación completa/nativa Windows
  e instalables quedan en P115/P32. Los handlers heredados no cooperativos
  conservan propietario y estado stopping; no se promete terminación forzosa.

- [x] **P111 · Media (P2) · AUD-005 · Verificado, impacto condicionado por rutas.
  Destinos estables de exportación/importación.** `export_storage` calcula
  nombres respecto al ancestro común de los archivos presentes. Exportar solo
  `database/devices.json` y `database/groups.json` eliminó `database/` de las
  rutas; importar bajo otra raíz no reconstruyó esa disposición. Definir raíz
  explícita o destinos lógicos versionados en el manifiesto, con tratamiento
  documentado de exportaciones antiguas y rechazo de rutas inseguras.
  **Criterio de cierre:** ida y vuelta con archivos opcionales ausentes,
  raíces distintas y workspaces externos mantiene los destinos funcionales;
  comprobar compatibilidad, migración y referencias CLI/web si cambian contratos.
  **Avance en fuentes (03/11/2026):** manifiesto de exportación v2 con raíz
  relativa explícita o destinos lógicos; CLI exporta destinos lógicos y resuelve
  su importación con las rutas configuradas de la sesión, incluidos workspaces
  externos. El ZIP no decide rutas absolutas. Se conserva la lectura v1 y su
  disposición relativa histórica, sin adivinar directorios desaparecidos.
  Comprobados opcionales ausentes, raíces distintas, destino externo, mapa
  incompleto, alias duplicados y rutas inseguras. Quedan verificación general
  y certificación nativa. Al cerrar ese primer bloque P109 seguía pendiente;
  su avance posterior de recuperación durable figura en la entrada P109.

- [x] **P112 · Media (P2) · AUD-006 · Corregido en fuentes; medido en Linux.
  Acotar captura de salida remota.** En `apps/access/remote.py`,
  `capture_output=True` acumula stdout/stderr antes de aplicar `MAX_OUTPUT`.
  El límite de respuesta no limita la memoria de captura. Consumir ambos streams
  incrementalmente con presupuesto agregado y política de truncamiento/parada;
  contemplar limpieza y límites de disco si se usan temporales.
  **Criterio de cierre:** medir memoria máxima con salida grande y solicitudes
  concurrentes; verificar timeout, cancelación, ausencia de bloqueo de pipes y
  tamaño final. No describirlo como DoS demostrado ni acceso no autenticado.
  **Primer avance (04/11):** captura incremental no bloqueante de ambos pipes,
  presupuesto agregado de bytes y descarte del exceso. Sin temporales ni hilos
  lectores; grupo POSIX propio para limpiar descendientes. 31 pruebas de acceso
  y captura correctas con 16 MiB de salida, timeout y cancelación. Pendientes
  medición concurrente de memoria, Unicode/tamaño final y Windows. P112 abierta.
  **Segundo avance:** el límite final incluye el marcador traducido y evita
  excederse al decodificar bytes UTF-8 inválidos. Cancelación opcional del adaptador
  con estado 130; timeout conserva código 124 e identidad de error. Cuatro mensajes
  bilingües nuevos y regresiones con caracteres multibyte/bytes inválidos en en/es.
  **Medición Linux:** dos solicitudes emiten 128 MiB, retienen 1 MiB cada una;
  pico Python 3,29 MB y RSS máximo del padre 31.184 KiB en medición aislada.
  Timeout limpia el descendiente que conserva pipes abiertos. Contrato y límites
  documentados en ACCESS.md. **Cierre en fuentes (04/11):** 93 pruebas relacionadas
  correctas; cancelación durante ejecución, timeout, Unicode, concurrencia,
  limpieza POSIX y límites finales comprobados. Idiomas, catálogo, referencias,
  Ruff, formato, higiene y diff correctos. Certificación nativa Windows e
  instalables siguen en P115/P32; no se afirma limpieza de descendientes Windows.

- [x] **P113 · Media (P2) · AUD-007 · Corregido en fuentes. Validadores compartidos fuera
  de la TUI.** `core/settings_policy.py` y `core/settings_catalog.py` importan
  validadores y constantes de teclado/layout desde `apps/ip/interfaces/tui`.
  Extraer contratos y validadores puros a una capa compartida, conservando
  adaptadores e importaciones públicas compatibles; documentar las excepciones
  transitorias. No ampliar esta tarea a una reescritura del Core.
  **Criterio de cierre:** validación equivalente desde CLI, TUI y contexto
  sin interfaz; regresiones de imports históricos y comprobación automatizada
  de las dependencias permitidas. No se demostró un fallo funcional por este
  acoplamiento durante la auditoría.
  **Cierre en fuentes (04/11):** contratos puros extraídos a shared/tui_layout.py
  y shared/tui_keyboard.py. Core ya no importa módulos de interfaces; adaptadores
  históricos TUI reexportan clases, constantes y validadores. La lectura del teclado
  permanece en la TUI. 227 pruebas y 379 subpruebas correctas; proceso frío con
  imports de interfaces prohibidos y comprobación AST de dependencias incluidos.
  Referencias, catálogo, auditoría, Ruff/formato, higiene y diff correctos.
  No se cambian valores aceptados, firmas, IDs ni textos visibles; P115/P32 conserva
  certificación de distribución. Detalles y excepción de servicio en verificación.

- [ ] **P114 · Media (P2) · Mitigación implementada; investigación causal pendiente. Fallo intermitente de hilo
  en runtime de plugins.** En la selección de 139 pruebas de monitor/plugins,
  `test_worker_exits_when_owner_dies_even_without_windows_job` falló durante
  activación con `RuntimeError: can't start new thread`; pasó al repetir sola.
  Investigar secuencia de pruebas, recursos, límites de memoria y limpieza de
  procesos/hilos sin atribuir una causa antes de demostrarla ni relajar límites
  de seguridad para ocultar el fallo.
  **Criterio de cierre:** reproducción o evidencia suficiente de la causa,
  ejecuciones repetidas en conjunto y aisladas y comprobación de terminación
  del worker cuando muere el propietario; documentar dependencias del entorno.
  **Avance (04/11):** inyección controlada de rechazo de hilo demuestra dos
  huecos de limpieza del host: fallo del lector IPC antes de registrar el worker,
  y join de watchdog no iniciado que ocultaba la excepción original. Corregidos
  conservando límites; el hijo también reporta fallo de su watcher por IPC.
  No demuestra la causa del rechazo intermitente original; P114 sigue abierta.
  **Hallazgo posterior (04/11):** una nueva pasada reproduce rechazo de hilo
  al activar el plugin con threads nativos. Sondeos muestran VmPeak hasta
  130.568 KiB frente a RLIMIT_AS de 131.072 KiB, con RSS de unos 24 MiB.
  Se limita a una arena glibc dentro del worker Linux, sin aumentar límites:
  VmPeak medido baja a 73.228 KiB; 58 pruebas del runtime correctas. Mitigación
  de reserva medida, no demostración exclusiva de causalidad. P114 permanece abierta.


## Elegir el idioma del programa desde el instalador — 27/10/2026

- [ ] **P106 · Media · Implementada en fuentes; pendiente certificación de Setup.** Añadir una página del instalador con un
  selector desplegable del **idioma que utilizará LANCTL**. Obtener las opciones
  de los catálogos `.lang` disponibles en el repositorio oficial y contemplados
  para la distribución, usando sus metadatos e identificadores de idioma.
  La lista debe ampliarse al incorporar catálogos válidos, sin fijar en la
  interfaz una enumeración permanente de idiomas. Ejemplo comunicado: si hay
  catálogos de español, inglés, francés e italiano, ofrecer esas cuatro opciones.

  **Preselección solicitada:** tomar el idioma elegido para el asistente en
  **P105** y preseleccionar automáticamente su equivalente para el programa,
  cuando esté disponible. Por ejemplo, instalador en inglés → programa en
  inglés de forma inicial. El usuario puede cambiar esa selección; los dos
  idiomas son preferencias independientes. Si el equivalente no está disponible,
  ofrecer inglés como alternativa e indicarlo de forma comprensible.

  Instalar o incluir el catálogo seleccionado, validar formato, compatibilidad
  y placeholders y persistir la preferencia con los servicios de idiomas
  existentes, de modo que se aplique al primer arranque del programa. Resolver
  la procedencia/empaquetado y la consulta al catálogo oficial, falta de conexión,
  descarga fallida, catálogo inválido y ejecución silenciosa. En actualizaciones,
  definir la conservación de la elección existente y permitir cambiarla sin
  sobrescribir traducciones personalizadas inadvertidamente. Coordinar con
  P100 la cobertura de textos y con P105 el mapeo entre idiomas del asistente
  y códigos de los catálogos del programa.

  **Criterio de cierre:** lista derivada del catálogo disponible; incorporación
  de un idioma adicional; preselección coincidente con el instalador, cambio
  manual, alternativa cuando falte el idioma y primer arranque con la elección
  efectiva verificados. Comprobar actualización, modo silencioso y fallos de
  disponibilidad/validación sin dejar seleccionada una traducción sin instalar.
  **Indicación inicial:** solo registrar. La petición posterior de continuar
  las tareas del instalador autoriza la implementación del 27/10/2026.
  **Avance:** selector del programa separado del asistente; opciones generadas
  desde `bundled/languages/*.lang` y manifiesto con SHA-256. Se incluyen inglés
  y español, con incorporación de un tercer catálogo sintético probada sin
  modificar la enumeración del asistente. El bundle corresponde a las fuentes
  oficiales de esa distribución y funciona sin conexión: no hay consulta ni
  descarga de idiomas durante Setup. Preselección por idioma del asistente,
  alternativa inglesa y parámetros `/PROGRAMLANG` y `/CHANGEPROGRAMLANG`.
  Primer proceso real de LANCTL en español verificado; actualización conserva
  idioma y catálogos personalizados salvo cambio explícito. Se rechazan formato,
  placeholders, rutas, integridad y colisiones de nombres de catálogo antes de
  seleccionar una traducción inválida o sobrescribir otra. Setup comprueba el
  resultado de `setup-defaults`; no confirma éxito si falla. Falta compilar y
  recorrer el Setup elevado/silencioso real en Windows. P100 conserva la
  cobertura completa de cadenas como trabajo independiente.

## Selector inicial de idioma del instalador — 27/10/2026

- [ ] **P105 · Media · Implementada en fuentes; pendiente recorrido nativo.** Al arrancar el instalador, mostrar un
  selector desplegable para elegir el idioma del asistente antes de continuar.
  La primera distribución incluirá dos opciones: **English** y **Español**;
  el usuario elegirá una para esa ejecución. Preparar la estructura de idiomas
  y traducciones para añadir más opciones en el futuro.
  Aplicar el idioma elegido a las páginas estándar y personalizadas, títulos,
  botones, ayudas, validaciones, avisos, componentes y tareas adicionales,
  incluida la casilla de autocompletado prevista en P104. Centralizar los
  textos traducibles y mantener claves y placeholders coherentes entre idiomas.
  Definir la selección inicial y el comportamiento en actualización,
  desinstalación e instalación silenciosa.
  **Criterio de cierre:** selector visible al inicio; recorrido completo del
  instalador comprobado en inglés y español, sin mezclas de idiomas ni textos
  recortados, y procedimiento documentado para incorporar otro idioma.
  **Indicación inicial:** solo registrar. Implementación autorizada por la
  petición posterior de continuar las tareas del instalador.
  **Avance — 27/10/2026:** `[Languages]` inglés/español y selector inicial
  explícito; mensajes estándar de los `.isl` de Inno y mensajes propios
  centralizados en `packaging/inno/messages.iss`, con paridad de claves y
  placeholders comprobada. Se localizan componentes, tareas, ayudas, temas,
  estados, validaciones y nombres descriptivos de accesos. El asistente conserva
  idioma y tareas al actualizar y admite `/LANG=en|es`. La CI incorpora una
  compilación del asistente con archivos inertes, sin instalarlos ni publicarlos;
  ese job todavía no se ha ejecutado desde este entorno Linux. Falta verificación
  de recortes y flujo de instalación/desinstalación en Windows real.

## Autocompletado Lua opcional en el instalador — 27/10/2026

- [ ] **P104 · Media · Implementada en fuentes; pendiente Windows/Clink real.** Añadir a una ventana del instalador de
  Windows una casilla para elegir si se activa en la terminal el autocompletado
  de comandos y argumentos definido en `packaging/clink/lanctl.lua`.
  Actualmente el instalador incluye el Lua y ejecuta `completions install`
  automáticamente; la opción de añadir LANCTL al PATH es independiente.
  La nueva elección debe controlar el registro del Lua para el usuario
  correspondiente y explicar que funciona en CMD con Clink, sin presentar
  esa integración como soporte de PowerShell o Linux.
  Definir y comprobar el estado inicial de la casilla, instalaciones silenciosas,
  conservación de la elección al actualizar y tratamiento de registros previos;
  contemplar Clink ausente y la instalación elevada sin modificar perfiles
  ajenos. Mantener la retirada acotada del registro al desinstalar.
  **Criterio de cierre:** casilla visible y comprensible; instalación con y sin
  selección, actualización y desinstalación verificadas en Windows, con Clink
  presente/ausente y registro asociado al usuario correcto.
  **Indicación inicial:** solo registrar. La petición posterior de continuar
  las tareas del instalador autoriza la implementación del 27/10/2026.
  **Avance:** casilla Clink independiente de PATH, con explicación de su alcance
  CMD y de Clink ausente. El registro queda condicionado a esa tarea y se
  ejecuta como usuario original; al desmarcar se solicita retirar únicamente
  el registro de esa distribución para ese usuario. Se conserva la elección
  de tareas en actualizaciones. La primera migración desde Setup sin casilla
  mantiene el intento de registro histórico, salvo `/TASKS` o `/MERGETASKS`
  explícitos; después se conserva la elección del usuario. No se modifica el
  perfil de otra cuenta. La retirada elevada desde otra cuenta sigue pendiente
  en P48; no se declara certificada por pruebas de fuente.

## Proyecto seleccionado en LANCTL no reflejado en LANIP — 27/10/2026


  **Resultado esperado:** LANIP utiliza y muestra el proyecto elegido en LANCTL,
  tanto al abrirse como al cambiar de proyecto con ambas ventanas abiertas,
  sin mezclar datos ni descartar una edición. Mantener la selección centralizada
  en LANCTL conforme a P88 y las guardas contra operaciones de otro contexto.
  **Criterio de cierre:** reproducción nativa del caso, regresiones de arranque
  y sincronización, pruebas con/sin proyecto, dos VLF diferenciables, edición
  pendiente y escaneo en curso; nombre/contexto/inventario coherentes tras el
  refresco y comparación explícita con los demás launchers.


## Alta manual de elementos LANIP — 27/10/2026


## Corrección de ayuda del TUI principal — 27/10/2026

- [x] **Ayuda sin salir a CLI.** Caso comunicado: `help` suspendía el TUI de
  LANCTL, mostraba la salida CLI y pedía Enter antes de volver. La ayuda general,
  la de subcomandos y las opciones explícitas de ayuda se muestran ahora en una
  vista desplazable dentro de la misma pantalla alternativa. Flechas,
  RePág/AvPág e Inicio/Fin navegan; Esc o Enter vuelve al panel. También se
  muestran en esa vista `commands`, `pwd` y `version`.
  La CLI conserva su comportamiento. Las aplicaciones interactivas hijas siguen
  recibiendo sus flujos nativos. No se presenta este cambio como una
  reorganización integral de todas las pantallas TUI.
  Evidencia: pruebas de consola y del visor, pseudoterminal Linux con `help` y
  `help settings`, navegación, regreso sin abandonar la pantalla alternativa y
  restauración de los modos del terminal incluso ante fallo de renderizado.
  Falta comprobación manual en Windows. Detalle en `BACKLOG-VERIFICATION.md`.

## Correcciones ejecutadas — 26/10/2026

- **P96:** completada en fuentes. «Nuevo grupo» se encuentra en la barra inferior
  del inventario; sigue disponible sin equipo seleccionado, respeta operaciones
  en curso y modo remoto. Comprobados creación, teclado y tamaños 390–1280 px.


- **P91:** implementada la elección de carpeta desde Projects, con ruta efectiva,
  restauración automática y persistencia en `projectsDirectory`. Probados rutas
  relativas, carpeta inválida/sin escritura, cancelación del selector simulado,
  uso del destino al crear proyecto y conservación del VLF abierto. Se reutiliza
  el selector nativo existente; falta comprobar su interacción manual y Windows.
- **P93:** implementadas etiquetas locales de fecha/hora con zona horaria,
  distinción entre inicio real y primer registro conservado, orden cronológico
  y sufijos para sesiones simultáneas. Ambos selectores conservan IDs originales;
  el detalle permite consultar/seleccionar el ID. Comprobados refresco, fecha
  desconocida, etiquetas coincidentes y ajuste a 390 px en Chromium/Linux.

Evidencia y límites: [BACKLOG-VERIFICATION.md](BACKLOG-VERIFICATION.md),
sección «Correcciones locales P90/P96/P101 — 26/10/2026». Las demás incidencias
nuevas mantienen su estado; no se ha compilado ni publicado una distribución.

## Incidencias comunicadas — 26/10/2026


  **Pendiente explícito del usuario — 10/11/2026:** revisar conjuntamente los
  nombres y términos en inglés/español, sus traducciones y los archivos de
  idiomas correspondientes. Detectar mezclas de idiomas, traducciones ausentes,
  contradictorias o inconsistentes y nombres distintos para el mismo concepto
  entre launchers. Contrastar cada etiqueta con su función real, incluidos
  tipos de elementos, bandejas, acciones y menús de LANRACK/LANWIRE. Corregir
  las fuentes bilingües y regenerar catálogos `.lang`, JSON/manifiestos y fallback
  aplicables; verificar claves, placeholders y presentación en ambos idiomas,
  sin traducir IDs técnicos ni modificar paquetes personalizados del usuario.
  Se mantiene como revisión pendiente dentro de P100, sin duplicar su ID.


  **Inventario de trabajo:** los informes reproducibles se generan en
  `.tool-reports/languages/` y no se versionan como documentación.
  Véanse [los comandos y límites de la auditoría](LANG.md#informes-locales-de-auditoria).
  Se mantiene pendiente la revisión semántica y de los flujos Windows/Linux;
  la paridad de claves no certifica cobertura completa ni cierra P100.

  **Contrato de catálogo propuesto:** JSON `.lang` con `schemaVersion: 2`
  entero, metadatos `code`, `name`, `nativeName`, `region`, `version` y `author`,
  sección global `shared` y sección `launchers`. Cada launcher tendrá `shared`
  para textos propios reutilizados y `CLI`, `TUI`, `` para textos específicos,
  agrupados por pantalla, comando o función. Evitar duplicar acciones y estados
  comunes. Ejemplo de estructura; las claves mostradas conservan su identidad:

  ```json
  {
    "schemaVersion": 2,
    "meta": {
      "code": "en", "name": "English", "nativeName": "English",
      "region": "International", "version": "1.0", "author": "LANCTL"
    },
    "shared": {
      "actions": {"LANCTL.COMMON.ACTION.LIST": "List"}
    },
    "launchers": {
      "LANIP": {
        "shared": {},
        "CLI": {},
        "TUI": {},
          "manual": {"LANCTL.INVENTORY.MANUAL.TITLE": "Add device"}
        }
      }
    }
  }
  ```

  Mantener las claves públicas existentes y los IDs `a.b.c.d` de contratos;
  mover una cadena de sección no cambia su identidad. Definir un recorrido
  determinista que normalice el árbol a un índice por clave y rechace claves
  duplicadas, metadatos/estructuras inválidos y placeholders incompatibles.
  Separar la versión del esquema de la versión del contenido. El cargador
  actual convierte `schemaVersion` con `int(...)`: sustituir esa aceptación
  ambigua por validación explícita de versiones, sin truncar valores como 1.2.
  Admitir catálogos v1 planos y v2 mediante adaptadores, con exportación v2 y
  migración documentada que conserve textos personalizados. No sobrescribir
  archivos locales ni reinterpretar esquemas desconocidos silenciosamente.

  **Servicio y distribución:** mantener un único contrato de resolución en
  `shared/i18n.py`, consumido por CLI/TUI y por HTML/JavaScript mediante el
  puente existente. El Core expone mensajes estructurados sin depender de una
  interfaz concreta. Definir selección de idioma, normalización de códigos,
  fallback regional/base/inglés, comportamiento de claves desconocidas y
  actualización de vistas; indicar si algún cambio requiere reinicio.
  Resolver traducciones al presentar, sin persistir texto localizado como
  identidad ni evaluar contenido de los catálogos como código o HTML.
  Validar parámetros y escapar según el destino de presentación.
  Establecer inglés como referencia completa reproducible y mantener paridad
  del español de fuentes, sin confundirla con instalación o cobertura global.
  Conservar la ruta histórica `data/lc/languajes` mediante su adaptador a
  `data/lc/config/languages`, y `languajes.json` como índice generado.
  Revisar instalación, validación, listado, información, exportación y paquetes
  Windows/Linux; una instalación nueva mantiene inglés como idioma inicial.
  Incorporar nuevas claves mediante fallback/actualización compatible sin
  perder personalizaciones. No versionar los catálogos locales generados.
  Para plugins, conservar namespace, propietario, permisos y ciclo de
  registro/retirada; definir su cobertura aparte del catálogo del Core.

  **Datos técnicos que no se traducen ni modifican mediante `.lang`:**
  contenido original de logs, excepciones, trazas y salida directa de procesos,
  dispositivos o herramientas; comandos/opciones, claves JSON y nombres de API;
  IDs/códigos/orígenes de error, evento, función y tarea; IP, MAC, rutas,
  nombres, valores y datos del usuario. Las etiquetas y explicaciones de la
  interfaz sí son traducibles. Un error puede presentar una explicación
  localizada junto a detalles técnicos originales; el cambio de idioma no
  altera el registro almacenado, su origen ni la salida técnica exportada.
  Los parámetros insertados se conservan literalmente. La prohibición afecta
  a la traducción; se mantienen los controles vigentes de permisos, ocultación
  de secretos y escape seguro al mostrar los datos.

  **Plan de ejecución y comprobación:**
  1. Inventariar cada texto visible con launcher, interfaz, pantalla/flujo,
     archivo/línea, clave, origen y condición traducible/técnico; incluir
     frontend, mensajes de servicios y contenido dinámico. Contrastar el
     inventario con los flujos reales, no solo con búsquedas de literales.
  2. Implementar contrato v2, adaptadores v1, validadores, exportación y puente
     común; mantener llamadas y claves compatibles durante la transición.
  3. Migrar por launcher las tres interfaces disponibles y componentes comunes,
     manteniendo mensajes técnicos originales y sin duplicar reglas de negocio.
  4. Añadir control automatizado de claves ausentes/huérfanas, duplicados,
     placeholders, catálogo de referencia y literales visibles nuevos fuera
     del sistema; excepciones técnicas explícitas y revisables. Mostrar
     cobertura por launcher/interfaz contra el inventario y distinguirla de
     la completitud de cada idioma. No afirmar 100 % global usando solo las
     claves ya registradas.
  5. Probar catálogos v1/v2, versiones desconocidas, actualización instalada,
     personalizaciones, fallback, parámetros, plugins y cambio de idioma;
     comprobar que logs, IDs y salidas técnicas conservan su contenido.
     Validar ayudas, errores y flujos CLI, TUI de los seis launchers,
     aliases y terminal integrada, con datos temporales.
  6. Verificar textos largos, Unicode, saltos, anchos, foco, accesibilidad y
     ausencia de recortes/desbordamientos en tamaños admitidos; coordinar
     con P94. Actualizar `docs/LANG.md`, referencias CLI/web y pruebas; ejecutar
     controles de higiene y, si cambian puntos de error, regenerar y comprobar
     `errorList.txt` sin perder su origen. Certificar instalables Windows/Linux.

  **Criterio de cierre:** inventario completo contrastado con flujos y matriz
  de los seis launchers; todos los textos traducibles consumidos desde el
  catálogo, sin claves crudas ni mezclas injustificadas; compatibilidad v1/v2,
  fallback y personalizaciones verificados; datos técnicos originales intactos;
  cobertura trazable, controles automáticos y comprobación visual/nativa de
  distribuciones superados. Esta anotación amplía P100; no implementa todavía
  la migración ni declara completada la internacionalización.

- [ ] **P98 · Alta · Base de servicios implementada; integración del entorno provisional y auditoría nativa pendientes.** Revisar las
  acciones disponibles sin proyecto seleccionado en todos los launchers.
  El usuario observa restricciones excesivas: **LANIP → Scan debe permitir
  descubrir una red aunque todavía no exista proyecto**. Mantener disponibles
  las acciones independientes de proyecto, como abrir/crear proyecto,
  configuración de programa, ayuda y diagnóstico/reporte.
  **Ampliación expresa del usuario:** no limitar este modo al escaneo:
  permitir crear, editar, eliminar y gestionar todo el entorno sin seleccionar
  previamente un proyecto, mediante un entorno provisional compartido por los
  launchers. Mantener permisos, validaciones de dominio y protección contra
  cambios de contexto entre ventanas. La ausencia de VLF no debe ser por sí
  sola una causa de bloqueo. Coordinar con P99 su guardado y cierre.
  Definir cómo conservar los datos y modificaciones de ese entorno y su
  posterior guardado como proyecto, evitando pérdidas o mezcla con datos de
  otros proyectos o con el inventario histórico local.


- [ ] **P95 · Propuesta funcional y visual · Pendiente de decisión.** Hacer
  pulsable la versión mostrada en la barra de información inferior para
  consultar las versiones publicadas en GitHub y presentar una columna con
  estética de cronograma de versiones. Mostrar la versión instalada como
  referencia, las versiones estables inferiores y las superiores tanto
  estables como preliminares (alpha/beta/rc). Diferenciar claramente versión
  instalada, estable y preliminar; incluir versión, fecha de publicación y
  acceso a las notas de cada Release. La consulta no implica instalar ni
  actualizar automáticamente.
  Usar las Releases públicas del repositorio oficial como fuente; las ramas
  `stable/VERSION` son fotografías inmutables y `main` es desarrollo, no una
  versión estable. Resolver la estabilidad conforme a los metadatos de Release
  y las reglas de distribución, sin inferirla únicamente de sufijos históricos.
  Comparar versiones con el esquema real de LANCTL, no lexicográficamente ni
  solo por fecha, y contemplar versiones locales sin Release correspondiente.
  Concretar cómo presentar la comparación entre preliminares y estables de
  una misma versión base y el alcance/paginación del historial antiguo.
  Mostrar carga, consulta sin novedades, errores de red y límites de GitHub
  de forma comprensible, permitiendo reintentar sin bloquear la interfaz.
  **Criterio de cierre:** propuesta visual acordada; cronograma y filtrado
  verificados con versiones anteriores estables, superiores estables y
  preliminares, versión instalada ausente de GitHub y fallos de consulta;
  enlaces dirigidos a las Releases oficiales y ninguna actualización implícita.


- [ ] **P92 · Propuesta escrita preparada; decisión visual pendiente.** Evaluar si el
  cambio de tema debe adaptar el color o la variante de los iconos que
  identifican LANCTL y sus aplicaciones. El usuario plantea su conveniencia
  y pregunta si también puede cambiar el icono con el programa compilado;
  todavía no se ha acordado un recoloreado ni un diseño concreto.
  Revisar contraste, legibilidad e identidad en los temas disponibles.
  Distinguir los iconos internos de la interfaz, el icono de ventana/barra
  de tareas y los iconos del ejecutable, accesos directos y lanzadores del
  escritorio. Las variantes internas pueden seleccionarse en ejecución si
  están incluidas o se cargan como recursos; el empaquetado debe contemplarlas.
  El icono incrustado del ejecutable es un recurso de distribución: cambiarlo
  requiere normalmente reconstruir y volver a firmar cuando corresponda.
  Los accesos directos/lanzadores tienen mecanismos propios y cachés del SO;
  no asumir actualización automática de todos los iconos al cambiar el tema.
  **Avance 04/11/2026:** revisión de fuentes, variantes A/B y contraste de los
  cinco temas en [ICON-THEME-PROPOSAL.md](../../.docs/lanctl/cleanup-2026-12-12/docs/ICON-THEME-PROPOSAL.md). Se recomienda
  adaptar símbolos internos con tokens y conservar los iconos del sistema.
  No se han modificado recursos ni aprobado un recoloreado general.
  **Siguiente paso:** elegir variante y revisar una muestra visual, conservando identidad y
  contraste; si se aprueba, validar el cambio de tema en ejecución y en
  distribuciones compiladas de Windows y Linux, con límites documentados.


  **Ampliación comunicada — 26/10/2026:** al intentar cerrar las ventanas
  de los distintos launchers aparece el mismo error de los tres argumentos;
  el usuario observa el problema en todas las ventanas. Registrar este caso
  dentro de P90, sin atribuir todavía una causa distinta ni dar por reproducida
  toda la matriz. El flujo de cierre usa acciones del puente como
  `project_state`, `save_project` y `request_close`; determinar cuál falla en
  cada recorrido. El impacto incluye impedir el cierre normal y comprometer
  el flujo de decisión de guardado, sin evidencia actual de pérdida de datos.


## Estado vigente — 24/10/2026, auditoría de datos y tareas


Informe, escenarios, archivos, impacto y pruebas requeridas:
[DATA-TASKS-AUDIT-2026-10-24.md](../../.docs/lanctl/cleanup-2026-12-12/docs/DATA-TASKS-AUDIT-2026-10-24.md).
Los cierres anteriores conservan su alcance; estos hallazgos amplían las rutas y
los escenarios comprobados. Se anteponen las pérdidas de datos y mezclas de
contexto a nuevas funcionalidades. **Primera corrección recomendada:
REF-ACCESS-wol-permissions; después REF-DATA-import.**

El usuario precisa que la revisión solicitada buscaba evaluar migrar el proyecto
a otro lenguaje. Solicita añadir todos los fallos al backlog y comparar C#/.NET,
Rust y Go, además de una arquitectura multilenguaje sincronizada y bibliotecas
Python propias escritas en C/C++. La entrega es de análisis y documentación; no inicia estas
correcciones ni una reescritura. Véase
[LANGUAGE-MIGRATION-ASSESSMENT-2026-10-24.md](../../.docs/lanctl/cleanup-2026-12-12/docs/LANGUAGE-MIGRATION-ASSESSMENT-2026-10-24.md).

| Orden | Pendiente de iniciar | Alcance / dependencia |
| --- | --- | --- |
| 0 | REF-ACCESS-wol-permissions · Crítica | DT-12: `wol.send` permite configurar plantillas y solicitar comandos SSH con credenciales vinculadas; autorización por acción y efectos. |
| 1 | REF-DATA-import · Alta | DT-01: snapshot validado y rollback bajo lock; límites de importación R-03. |
| 2 | REF-DATA-workspace · Alta | DT-02: recuperación de materialización conjunta de devices/grupos/físico/metadatos. |
| 3 | REF-MON-context · Alta | DT-03/04: proyecto solicitado = inventario ejecutado; muestras/estados separados por proyecto, migración explícita. |
| 4 | REF-MON-lifecycle · Alta | DT-05/09: singleton, arranque/parada confirmados y compensación de submit; revisar R-05/06. Depende del contrato de contexto anterior. |
| 6 | REF-WOL-execution · Alta | DT-10 antes de DT-06: origen de timeout y políticas efectivas por paso, cooldown e intentos. |
| 7 | REF-MON-retention · Media | DT-08: agregados históricos conservados al purgar; depende del ámbito/migraciones monitor. |
| 8 | REF-PLUGIN-storage · Media | DT-11: rechazar esquemas futuros antes de modificar; previo a migrar observaciones/plugins. |

- [ ] Completar REF-ACCESS-wol-permissions con regresiones de mínimo privilegio,
  variantes sintácticas y separación entre envío, configuración y ejecución SSH.
- [ ] Completar REF-DATA-import y sus regresiones de escritor concurrente,
  sustitución del ZIP, fallo parcial y recuperación.
- [ ] Completar REF-DATA-workspace y comprobar fallos en cada escritura y reapertura.
- [ ] Completar REF-MON-context sin atribuir automáticamente datos históricos ambiguos.
- [ ] Completar REF-MON-lifecycle con pruebas de competencia, fallo de arranque y parada.
- [ ] Completar REF-WOL-execution conservando opciones e identificadores públicos.
- [ ] Completar REF-MON-retention con buckets parcialmente afectados por limpieza.
- [ ] Completar REF-PLUGIN-storage y enlazar su contrato con REF-P34-migration.
- [ ] Medir y tratar R-01/02/04/07: coste del historial/VLF, cancelación, salida
  remota y confirmación de órdenes. Se mantienen como riesgos por inspección,
  separados de los defectos reproducidos.
- [ ] Verificar R-05/06 dentro de REF-MON-lifecycle: migraciones SQLite
  interrumpidas y concurrencia de incidencias/transiciones.
- [x] MIG-01 · Evaluación documental inicial: C#/.NET, Rust, Go, arquitectura
  híbrida y extensiones Python en C/C++. Viabilidad, límites y propuesta descritos
  en el informe; ninguna plataforma escogida ni migración iniciada.
- [ ] MIG-02 · Medir CPU, disco, red, memoria y conversiones en cargas representativas
  antes de seleccionar componentes nativos.
- [ ] MIG-03 · Definir contratos interoperables, propietario del estado, cambio de
  proyecto, permisos por acción, tareas y recuperación. Resolver defectos de las
  rutas correspondientes antes de considerarlas referencia de compatibilidad.
- [ ] MIG-04 · Evaluar un prototipo C/C++ con wrapper Python y pruebas diferenciales,
  solo tras identificar una función adecuada en MIG-02. Conservar API y datos.
- [ ] MIG-06 · Decidir arquitectura y adopción por etapas según evidencia y coste.
  No retirar Python antes de resolver compatibilidad de plugins; no introducir
  todos los lenguajes sin un beneficio demostrado.

REF-P34-migration, REF-P47-interface/P47, REF-P50-session/P50, P71 y P72 siguen
pendientes tras las prioridades de integridad. P40/P42 mantienen el bloqueo por
ausencia de editor oficial autorizado. Continúan las certificaciones nativas y
CI remoto. No se ha actualizado ni publicado la versión del programa.

## Corte anterior — 22/10/2026, cierre de P69

Esta sección conserva los resultados del cierre de P69; el orden vigente está arriba.
No se ha publicado ni instalado una versión estable nueva.

| Estado | Entradas | Verificación / dependencia pendiente |
| --- | --- | --- |
| Corregidas en fuentes | REF-P84, P84, P79, P80, P86, P87 | Inventario físico por proyecto y VLF; creación LANWIRE; historial IDF/IP; cierre compartido; etiquetas y tomas. Regresiones de servicios y navegador real. |
| Implementada y verificada | REF-P34-runtime | API de proceso v2 optativa, revocación por generación, terminación confirmada y bloqueo ante cierre fallido. Pruebas con procesos reales y ejecutable de comprobación. Mantiene la compatibilidad v1/trusted. |
| Implementadas y verificadas | REF-P69-settings; REF-P69-remote-lifecycle | Validación/autorización común y recuperación duradera del backend remoto, confirmación de propietario/revisión, parada y cambio de ámbito. Fallos persistentes conservan una reparación pendiente explícita, sin éxito falso. |
| Refactorización previa necesaria | REF-P34-migration → P34 | Adaptar plugins heredados y consolidar confirmaciones entre propietarios. El nuevo runtime no migra ni firma los paquetes existentes. |
| Desarrollo pendiente tras dependencias | REF-P47-interface/P47; REF-P50-session/P50; P71; P72 | Origen TCP/descubridores; snapshot de sesión viva y MCP; cinco páginas; inventario seguro de recursos y desinstalación completa. P71 tiene resueltos el ciclo remoto y la política de preferencias P69. |
| Bloqueo externo confirmado | P40/P42 | No hay editor oficial configurado ni paquetes firmados autorizados. Se mantiene el rechazo de trusted sin firma/confianza. |
| Certificación externa pendiente | P32, parte de P47/P48 y revisión visual nativa | CI de estas fuentes, Windows instalado/portable, Linux, SSH externo, varias NIC y desinstalación con otra cuenta. No equivale a pruebas unitarias ni a compilación. |


Prioridad recomendada en aquel corte: **REF-P34-migration**, adaptación de los plugins
heredados y consolidación de su estado entre propietarios. P69, REF-P69-settings y
REF-P69-remote-lifecycle quedan cerradas en fuentes; falta certificar el servicio
instalado/portable, Linux con su cuenta real y SSH externo, además de CI remoto.
La recuperación conserva el diagnóstico y bloquea otra modificación remota si
no consigue compensar un fallo persistente. REF-P84-session
cierra la dependencia de ciclo de vida de las consolas físicas y permite su
validación integrada de distribución con P84/P88; esa certificación sigue pendiente.
REF-P34-runtime satisface la dependencia técnica
de REF-P34-migration; P34 permanece abierto hasta adaptar los paquetes y
consolidar su estado global. P50 conserva su dependencia REF-P50-session.
Los planes pendientes están en la lista de refactorizaciones; requieren
implementación, no solo certificación.
La base física histórica se conserva aparte e importa solo por acción explícita,
conforme a la respuesta del usuario; no se han migrado datos reales.

## Revisión de pendientes solicitada — 17/10/2026, segundo ciclo


| Orden | Objetivo / alcance | Archivos previstos | Dependencias e impacto | Riesgo |
| --- | --- | --- | --- | --- |
| 1 | P34: comprobar autorización vigente en cada acceso al Core, invalidar referencias antiguas, propagar revocaciones y separar limpieza de locks. Exponer los límites del runtime trusted heredado. | `core/plugins/manager.py`, `api.py`, nuevo servicio de autorización y regresiones de plugins. | Esperar cierre del build en curso; conservar firmas públicas y autorización explícita. Hilos nativos heredados requieren una migración de runtime, nunca declarar su terminación por quitar callbacks. | Crítico |
| 2 | REF-P47-interface/P47: enumerar redes reales y vincular las sondas a un origen seleccionado. | Servicios de descubrimiento, `core/network_interfaces.py`, CLI de escaneo y regresiones. | Contrato de selección explícita, máscara real, rechazo de interfaz desaparecida; ninguna sonda previa a confirmar. | Alto |
| 3 | P50: contrato de consulta de sesión viva, revisión y datos sin guardar antes del transporte externo. | `core/session.py`, servicios de consulta y adaptador MCP; pruebas de contexto y redacción. | Contexto explícito, revocación y autenticación. La disponibilidad en ChatGPT exige conexión externa real; no se confunde una prueba local con esa certificación. | Alto |
| 4 | P67/P68: comparar Coverage 7.10.6/7.16.2 y Ruff 0.16.2/0.17.0 con Python 3.10 y umbral 60 %. | `pyproject.toml`, documentación de herramientas; entornos de evaluación locales. | Evaluación aislada durante build; suite con ambas versiones sobre las mismas fuentes cuando quede libre. No fusionar PR ni publicar ramas estables. | Medio |


P35/P49/P51/P52/P53/P54 y P66 «Dimensiones» tienen implementación compartida;
su cierre se contrastará con el resultado integral y los artefactos del primer
ciclo. Las decisiones y resultados de este segundo ciclo se añaden a la matriz
de verificación, conservando el historial anterior.


### Estabilización y comprobaciones GitHub — 17/10/2026

El usuario solicita corregir fallos persistentes/intermitentes y preparar la
próxima estable. Se anteponen los fallos reproducibles de seguridad y CI a las
nuevas opciones del instalador. No se cambia la versión ni se publica una estable
durante esta validación.

- [x] Resolver el fallo repetido de `dependency-review`: grafo de dependencias
  desactivado, activado y verificado mediante reintentos reales de las PR 23/25.
- [x] Endurecer cabeceras HTTPS: tipos MIME fijos para recursos publicados y
  validación de identificadores de sesión; pruebas TLS contra inyección.
- [x] Sustituir confianza SSH automática en dos pruebas por la clave efímera
  conocida; verificar salidas de metadatos/TUI/higiene sin contraseñas.
- [x] Corregir fuga del hash de contraseña al crear un usuario remoto desde
  CLI: proyección explícita de metadatos, clave `passwordHash` vacía por
  compatibilidad y nueva señal `passwordConfigured`; autenticación conservada.
- [x] Corregir nombre y selección de última versión del workflow estable,
  manteniendo el canal experimental. No se ha publicado ni movido ningún tag.
- [x] Comparación integral Coverage 7.10.6/7.16.2 sobre fuentes idénticas:
  ambas pasan 1.208 pruebas y 645 subpruebas, con cobertura idéntica 69,3568 %
  y umbral conservado del 60 %. Se adopta 7.16.2 (P67).
- [x] Verificación local final tras corregir el reintento del primer escaneo:
  1.270 pruebas (incluidas heredadas y navegador) y 645 subpruebas pasan;
  un caso POSIX omitido en Windows. Cobertura 69,9160 %, umbral 60 %.
  Este corte incluye P45/P48/P71.4 y rechazo previo de plataforma no compatible.
- [x] Reejecutar CodeQL sobre el candidato e inspeccionar el SARIF: el resultado
  de la PR 26 conserva #6 sobre `passwordRotatedAt`, una fecha, no el hash.
  El análisis completo de la rama registra diez resultados sobre rutas,
  fechas y metadatos; los tres de SSH/cabecera ya no aparecen.
  No se ocultan alertas; los avisos de `main` no se consideran cerrados antes
  de integrar y analizar esa rama.
- [x] Corregir el fallo exclusivo de CI Linux en la simulación de Windows:
  la prueba de interfaces ahora suministra `CREATE_NO_WINDOW` y verifica flags.
- [x] Corregir seis expectativas de rutas que fallaban en Windows CI con
  alias 8.3 (`RUNNER~1`). Reproducidas localmente con una ruta corta real:
  seis fallos antes, 16 pruebas correctas después; contrato canónico conservado.
- [x] Completar CI de la PR 26 sobre `7a60daa`: Linux y Windows Python
  3.10/3.11 correctos en 39071429147, con navegador en Windows.
- [x] Completar paquetes 39071434470 sobre ese mismo código: Windows instalado
  y portable, Linux amd64/arm64; instalación, actualización y desinstalación
  correctas. El job de publicación se omite; no se crean releases ni tags.
- [x] Compilar los seis launchers y Setup actualizado: 398 entradas,
  recursos/módulos y parser comprobados; Inno termina con código 0.


Estado consolidado el **17/10/2026**; se conserva debajo el historial del 16/10. Los puntos marcados tienen corrección o
verificación local con evidencia en [la matriz de comprobación](BACKLOG-VERIFICATION.md).
La validación de plataformas externas sigue separada; las marcas no equivalen
a certificar instaladores ni sistemas que no se han ejecutado.

## Coordinación no visual AUDITOR — 17/10/2026


| Tarea | Objetivo y archivos de AUDITOR | Dependencias / impacto | Riesgo | Resultado en fuentes |
| --- | --- | --- | --- | --- |
| P49 | TUI incremental en `apps/monitor/log_tui.py`, `log_stream.py`, `bootstrap/lanmon.py`. | Reutiliza lector, limita lotes y memoria, conserva `--follow`; cierre sin parar tareas. | Medio | Pausa, navegación, filtros y terminal independiente verificados en pruebas enfocadas. |
| P52 | Preparador `core/diagnostics.py` y adaptador `apps/monitor/bug_reports.py`. | Selección acotada, anonimización, agrupación de errores y nueva redacción al exportar; sin proyectos completos ni publicación automática. | Alto | Backend comprobado. Separa el preparador sin red del formulario GitHub; desbloquea esa parte de P50. |
| P66 «Dimensiones» | `core/rack_dimensions.py`, servicios rack/wire, base IDF, modelo NetworkRack y CLI/TUI de LANRACK. | 4–52 U y 10/19/21/23 pulgadas; conserva datos antiguos con advertencias y bloquea reducciones que excluyan equipos. | Alto | Validación y persistencia compartidas comprobadas. La otra entrada P66 «Frentes» conserva su ID y estado. |
| P46 | `plugins/selection.py`, `builtin.py`, `core/installation.py`, instalador. | Selección inicial all/none/individual persistente; actualización conserva elección y permisos. P40 impide certificar uso de trusted oficiales. | Alto | Backend verificado; fuente del instalador preparada, pendiente empaquetado/certificación. |
| P45 | Cinco temas con preview en `packaging/inno/LANCTL.iss`; `setup-defaults` consume el mismo validador. | P35/P46 implementadas en fuentes; actualización no sobrescribe configuración existente. | Medio | Implementación preparada; la compilación/prueba visual del instalador corresponde a integración final. |
| P47 | `core/network_interfaces.py`, enumeración de interfaces, CLI `list --interface` y transporte ICMP/ARP con origen explícito. | Selección de NIC/rango real, usuario normal y confirmación antes de sondas. | Alto | 132 pruebas y 10 subpruebas pasan. REF-P47-interface conserva TCP/descubridores y certificación nativa varias NIC/Linux. |
| P48 | `core/clink_integration.py`, Lua, instalador, `portable/prepare.ps1`, script de build. | Solo carpeta de esta distribución/usuario; no ejecutar PATH de usuario al desinstalar elevado. Falta desinstalación desde otra cuenta. | Medio | CMD/Clink 1.9.34 real: completado de los seis launchers, registro repetido y retirada verificados. Corregido código 1 de operación ya aplicada; registro original restaurado. |
| P34 | Concesiones por activación, comprobación de autoridad, retirada de referencias y limpieza fuera de locks implementadas; 119 pruebas pasan. | REF-P34-runtime sigue necesaria: hilos y efectos nativos del trusted heredado no son cancelables desde la API. | Crítico | `runtime_status` distingue acceso al Core, limpieza pendiente y reinicio requerido. No se declara revocación nativa completa. |
| P40/P42 | Artefactos LCP oficiales y confianza real. | Requiere editor/clave y paquetes firmados autorizados; no crear identidad ficticia. | Alto | Bloqueo externo mantenido. |
| P50 | Puente MCP de consulta y diagnóstico. | REF-P34-runtime, contrato de snapshots de sesión viva/revisión y transporte autenticado verificable; el coordinador actual solo comparte metadatos. | Alto | Preparador P52 disponible; puente no implementado ni certificado. No sustituir cambios sin guardar por lectura del VLF. |
| P32 | Certificación de distribución. | Windows instalado/portable y Linux amd64/arm64 pasan en GitHub sobre `7a60daa` (39071434470). SSH externo y varias NIC siguen pendientes. | Alto | Evidencia por commit y plataforma; no se confunde compilación o SSH de loopback con certificación de red externa. |

Refactorizaciones necesarias antes de reanudar las tareas bloqueadas:

- [x] **REF-P84-session · Alta.** Completada el **22/10/2026**, sobre
  REF-P84-save-modes y P88. CLI/TUI LANWIRE/LANRACK aplican cierre, consulta,
  cancelación y temporizador mediante un propietario común. Las siguientes
  operaciones renuevan el servicio según la selección; las ediciones/guardados
  en curso conservan el proyecto de origen. `--database` permanece fija incluso
  si coincidía con el proyecto inicial. La TUI invalida formularios antiguos.
  Un fallo de cierre permite reintentar; EOF y comandos aislados no preguntan.
  Un temporizador por consola persistente, reintentos y parada sin dejar un
  escritor activo. Archivos: `core/projects/console_session.py`, entradas wire/rack,
  TUI físico y callbacks opcionales del anfitrión común; tres archivos de pruebas.
  48 regresiones nuevas, 124 pruebas enfocadas finales y suite completa correcta.
  Permisos, formatos y contratos compatibles; recursos y ciclo conservados.
  Resuelta la dependencia técnica de ciclo de vida; queda certificación nativa
  y distribución, no una segunda implementación. Evidencia:
  [BACKLOG-VERIFICATION.md](BACKLOG-VERIFICATION.md).

- [ ] **REF-P34-migration · Alta.** Adoptar la API de proceso versionada en los
  paquetes que aún requieren `trusted`. Inventariar sus contratos y desarrollar
  adaptadores de red/almacenamiento/monitorización/credenciales únicamente con
  permisos y contexto explícitos. Archivos: `plugins-src/`, adaptadores RPC,
  contratos y pruebas de cada paquete; no cambiar firmas ni permisos de los
  LCP publicados. REF-P34-runtime ya satisface la dependencia técnica; los artefactos oficiales dependen
  además del editor autorizado P40/P42. Consolidar en P34 las confirmaciones
  de cada propietario antes de anunciar una terminación global en las vistas.
  Riesgo alto por efectos nativos y datos sensibles; mantener el aviso de
  reinicio para runtimes heredados. La infraestructura v2 no completa por sí
  sola P34/P50 ni entrega plugins oficiales nuevos.


- [x] **REF-P69-remote-lifecycle · Alta · Completada el 22/10/2026.** Registro
  privado de intención/recuperación, revisión del propietario, confirmación del
  listener y compensación alrededor del guardado final de preferencias. Los
  cambios `service`/`user` y de endpoint detienen el propietario anterior;
  se conservan por separado ámbito de archivos y tipo de proceso heredado.
  Una parada no confirmada o reparación fallida mantiene identidad y registro,
  impide ocultar el fallo con otro cambio y se reintenta al abrir LANCTL o al
  volver a modificar el backend. No copia usuarios/sesiones ni rota claves
  preexistentes; preserva cambios ajenos y los lectores de almacenes migrados.
  Archivos: `apps/access/settings_lifecycle.py`, `runtime_state.py`, `settings.py`,
  `processes.py`, `runtime.py`, `service.py`, `store.py`, servidores SSH/HTTPS,
  adaptadores de preferencias y bootstrap. Riesgo **Alto**, dependencia previa
  satisfecha por la política REF-P69-settings. **43 regresiones nuevas**, procesos
  reales y suite completa correctos. Desbloquea P69/P71; la certificación con
  cuentas de servicio instaladas, Linux/Windows/SSH externo y CI sigue pendiente.
  Evidencia detallada en [BACKLOG-VERIFICATION.md](BACKLOG-VERIFICATION.md).

- [ ] **REF-P47-interface.** Completar el origen explícito de TCP y de los
  descubridores mDNS/SSDP/WSD, y certificar varias NIC en Windows/Linux.
  La enumeración con máscara real y la vinculación ICMP/ARP ya están
  implementadas; el modo explícito omite los mecanismos que aún no garantizan
  ese origen. No introducir escaneos fuera del rango confirmado. Impacto
  transversal en descubrimiento, riesgo alto; requisito para completar P47.

- [ ] **REF-P50-session.** Antes del puente MCP, definir un proveedor de snapshot
  del proceso propietario con revisión, contexto de sesión/proyecto explícito,
  caducidad al cerrar/cambiar de proyecto y datos temporales aún no guardados.
  Seleccionar campos por capacidad y excluir credenciales. El coordinador solo
  contiene metadatos y `_SESSION_DEVICES` es memoria de proceso: leer un VLF
  desde el servidor no cumple ese contrato. Riesgo alto, impacto en sesión e
  inventario; REF-P34-runtime ya aporta el transporte y la revocación, pero no
  sustituye este contrato de sesión ni aporta por sí solo el adaptador MCP.

Orden vigente tras esta revisión: P69, REF-P69-settings y
REF-P69-remote-lifecycle completadas; continuar con los adaptadores de REF-P34-migration sin cambiar
contratos de paquetes existentes; completar REF-P47-interface y la
certificación externa P32/P48; configurar el
editor autorizado antes de cerrar P40/P42. P50 requiere además el contrato de
sesión viva REF-P50-session. P45 está comprobada por el usuario; P67/P68 están
aplicadas y verificadas. Las nuevas páginas y opciones P70–P73 conservan su
planificación separada, salvo la creación inicial de cuentas de P71.4.


## Orden de ejecución validado — 16/10/2026


| Orden / tarea | Objetivo | Módulos y archivos afectados | Dependencias y conflictos detectados | Riesgo | Impacto / estado actual |
| --- | --- | --- | --- | --- | --- |
| 2 · P40 | Distribuir y verificar los LCP oficiales firmados. | `core/plugins/package.py`, `publishers.py`, `builtin.py`, `bundled/*.lcp`, `bundled/plugin-catalog.json`, herramientas de empaquetado y pruebas de instalación. | Requiere identidad/clave del editor y artefactos autorizados. P34 para certificar revocación en caliente; la firma del paquete puede prepararse en paralelo. No generar una identidad oficial ficticia. | Alto | Desbloquea uso de los cuatro plugins `trusted` y la entrega de P46. Bloqueada externamente para publicar firmas reales. |
| 2 · P42 | Conservar evidencia y seguimiento del bloqueo de mDNS/SSDP. | `docs/BACKLOG.md`, `docs/BACKLOG-VERIFICATION.md`; mismos módulos de P40. | Alias de seguimiento de P40, no una segunda implementación. | Bajo | Se cerrará junto a P40 cuando exista evidencia de instalación real. |
| 4 · P46 | Respetar selección de plugins opcionales durante instalación y actualización. | `core/plugins/builtin.py`, `core/data_migration.py`, `LANCTL.spec`, `packaging/inno/LANCTL.iss`, `scripts/build-windows.ps1`, pruebas de distribución. | P44 completada; P40 para entregar plugins `trusted` utilizables. Definir exclusión persistente para que el bootstrap no reinstale lo omitido. | Alto | Cambia instalación/primer arranque sin conceder permisos. Antes de P45 y de certificar P47. |
| 8 · P48 | Empaquetar y registrar Clink para el usuario correcto, con desinstalación acotada. | `packaging/clink/lanctl.lua`, `README.md`, `packaging/inno/LANCTL.iss`, `scripts/build-windows.ps1`, `packaging/portable/`, `tests/test_clink.py`, `test_distribution.py`. | P54 para certificar el catálogo final de opciones; instalación puede prepararse antes. Requiere CMD con Clink real y pruebas de actualización, sin registrar en la cuenta administrativa equivocada. | Medio | Afecta PATH/completado y paquetes; no retirar scripts ajenos ni duplicar registros. Pendiente. |
| 13 · P50 | Puente MCP externo de consulta y diagnóstico con contexto explícito. | `core/plugins/api.py`, `contracts.py`, `core/session.py`, `coordination.py`, `session_context.py`, proyectos; plugin/adaptador MCP nuevos; diagnóstico de P52 y pruebas de permisos. | P34 y contrato de sesión/revisión; reutilizar el preparador de P52 sin su navegación GitHub. Definir transporte/autenticación con documentación vigente de los clientes antes de implementar. Control con escrituras queda para una fase posterior. | Alto | Frontera externa: no exponer secretos, confundir datos guardados con cambios en memoria ni elegir arbitrariamente una sesión. Pendiente de diseño de conexión. |
| Cierre de candidato · P32 | Certificar instalación, actualización, portable, Linux ARM64 y acceso remoto. | `.github/workflows/release.yml`, `scripts/build-windows.ps1`, `build-linux.sh`, `tests/portable_smoke.py`, smokes nativos y documentación de validación. | P44 completada; P34 y todos los cambios incluidos en el candidato; identidad de versión/artefactos congelada. Requiere Windows limpio, Linux ARM64 y otro equipo SSH. No exige implementar todas las funciones futuras del backlog. | Alto | Evidencia reproducible por plataforma. Las pruebas locales pueden adelantarse; la certificación externa sigue bloqueada por entornos pendientes. |

Plan acotado de P44, previo a implementación: reconocer únicamente el objeto
JSON vacío histórico en el lector compartido del registro; migrarlo a esquema 1
bajo el mismo lock que usan los escritores, mediante sustitución atómica.
Mantener intactos los registros versionados, permisos, firmas y editores. JSON
roto, esquemas desconocidos y documentos no vacíos inválidos seguirán fallando
con su origen. Probar datos nuevos/antiguos, idempotencia, errores de escritura,
concurrencia y arranque LANIP; ejecutar después la suite completa. Si aparece
un bloqueo estructural que exija ampliar el alcance, detener este cambio y
registrar una refactorización con dependencia y estimación antes de continuar.


La suite completa pasa con 1.073 pruebas, 643 subpruebas, una omisión POSIX y
cobertura del 68,0842 %. Sigue pendiente el formato de seis archivos de cambios
anteriores, enumerados en la matriz de verificación; debe resolverse antes de
integrar. Los instaladores existentes todavía no incluyen esta migración.

## Prioridad alta: persistencia y fiabilidad

- [x] **P01.** Reproducir el fallo de `Ctrl+S` en el TUI y determinar qué cambios no se
  guardan: configuración, proyecto, inventario o estado de los gestores.
- [x] **P02.** Verificar el flujo completo de guardado: detección de cambios, validación,
  escritura transaccional, bloqueo, confirmación visual y recarga posterior.
- [x] **P03.** Comprobar el comportamiento de `Ctrl+S` con proyecto activo, sin proyecto,
  en cada ventana modal y durante tareas de segundo plano.
- [x] **P04.** Revisar la carga de plugins: descubrimiento, dependencias, permisos,
  estados pendiente/activo/fallido, recarga y presentación de errores.

## Plugins: disponibilidad del botón de configuración

- [x] **P06.** Mostrar el botón de configuración únicamente en los plugins que ofrezcan
  opciones configurables. Si el plugin no dispone de ninguna, ocultar el botón
  para evitar abrir un panel vacío.

Criterio de aceptación: comprobar plugins sin opciones y plugins configurables,
incluidos los que todavía usan valores predeterminados y no tienen configuración
guardada. La visibilidad debe depender de las opciones disponibles, no de haber
guardado ajustes previamente, y actualizarse al recargar o actualizar el plugin.

## Project Manager

- [x] **P07.** Permitir guardar manualmente el proyecto seleccionado o activo.
- [x] **P08.** Añadir edición de nombre, descripción, autor, LAN, ubicación, empresa y
  responsable.
- [x] **P09.** Crear formularios modales con cuadros de texto para crear y editar los
  metadatos del proyecto.
- [x] **P10.** Validar los datos antes de escribir y pedir confirmación si existen
  modificaciones sin guardar.
- [x] **P11.** Refrescar el catálogo y la pestaña de información inmediatamente después
  de crear, editar, guardar, activar o eliminar un proyecto.

## Arranque de LANCTL y coordinación de launchers

Pendientes de revisión incorporados el 15/10/2026:

- [x] **P12.** Añadir una opción de configuración global y persistente para elegir
  **CLI, TUI o como interfaz preferida al iniciar LANCTL sin argumentos**.
  Debe aplicarse tanto al doble clic sobre el ejecutable principal como a su
  invocación desde una terminal. Los argumentos explícitos deben conservar su
  prioridad sobre esta preferencia. Verificar los tres modos en ambos arranques.


## Teclado y ayudas visuales

- [x] **P16.** Remarcar `→` con fondo blanco en el pie del menú Plugins.
- [x] **P17.** Auditar todos los pies de ventanas para encontrar teclas sin el fondo de
  tecla correcto, incluyendo flechas, teclas de función, `Supr`, `Enter`,
  `Esc` y combinaciones `Ctrl+…`.
- [x] **P18.** Revisar el editor de asignaciones: conflictos, teclas reservadas,
  desactivación con `None`, persistencia y restauración de valores iniciales.
- [x] **P19.** Verificar por separado qué atajos están activos y cuáles son visibles en
  la barra inferior.
- [x] **P20.** Comprobar que los atajos locales de una ventana no se ejecuten fuera de
  ella.

## Consola integrada del TUI

- [x] **P21.** Añadir más mensajes útiles sobre inicio y final de tareas, resultados,
  guardado, recarga, cambios pendientes y errores recuperables.
- [x] **P22.** Mantener los mensajes breves, con nivel y origen coherentes y sin desplazar
  innecesariamente la tabla principal.
- [x] **P23.** Revisar el historial, el límite de líneas y el ajuste al ancho disponible.

## Revisión estética general

- [x] **P24.** Auditar bordes, títulos, pestañas, separadores, colores de fondo,
  alineación y recorte en todos los overlays.
- [x] **P25.** Probar tamaños de terminal pequeños, medios y muy grandes, además de
  cambios de tamaño mientras el TUI está abierto.
- [x] **P26.** Verificar que las ventanas modales oculten correctamente las líneas del
  fondo y que el renderizado diferencial no deje residuos ni produzca parpadeo.
- [x] **P27.** Unificar el estilo de selección, campos editables, cambios pendientes,
  estados deshabilitados y mensajes de confirmación.

## Auditoría técnica

- [x] **P29.** Revisar concurrencia, bloqueos de archivos y escrituras simultáneas entre
  TUI, CLI, backend y plugins.
- [x] **P30.** Revisar tareas de segundo plano, cancelación, cierre seguro y liberación
  de recursos.
- [x] **P31.** Confirmar que errores, eventos, logs y puntos de extensión del core se
  emitan de forma coherente en todos los flujos anteriores.
- [ ] **P32.** Ejecutar pruebas de regresión en Windows instalado, Windows portable,
  Linux ARM64 y acceso remoto.
  Windows instalado/portable y Linux amd64/arm64 verificados por el workflow
  manual 39071434470 (`7a60daa`), incluyendo P45/P48/P71.4 y el rechazo de
  plataforma no compatible. Queda certificar acceso desde otro equipo, sin
  confundirlo con las pruebas TLS/SSH locales.
- [x] **P33.** Registrar durante la revisión cualquier hallazgo técnico adicional con
  pasos de reproducción, impacto y prueba de aceptación.

## Validación que sigue pendiente


## Próxima revisión: pendientes añadidos el 16/10/2026


- [ ] **P34.** Revisar el estado actual de los plugins y comprobar que su estado
  real se corresponda con el que muestra la interfaz. Esta nueva revisión
  complementa las comprobaciones anteriores de P04, P05 y P06.
  **Parcial — AUDITOR:** corregidas integridad y firma al activar/verificar,
  restauración segura al arrancar, dependencias, limpieza de runtimes,
  cuarentena persistente y escrituras concurrentes. Falta la propagación
  inmediata de cambios y revocaciones a todos los runtimes e interfaces ya
  abiertos; las operaciones con una revisión antigua se rechazan y piden recarga.
  Verificación final: 43 regresiones nuevas; suite completa con 1.013 pruebas y
  643 subpruebas aprobadas, 1 omisión POSIX y cobertura del 67,83 %.
  **Actualización 21/10/2026:** REF-P34-runtime completada; la API de proceso v2
  permite revocar generaciones activas y dependientes, detener código no
  cooperativo y comprobar el cierre local. La suite actual y los límites están
  al inicio del documento. Los paquetes `trusted` heredados siguen requiriendo
  adaptación/reinicio y falta consolidar las confirmaciones de todos los
  propietarios en las vistas; P34 permanece abierto mediante REF-P34-migration.
- [x] **P36.** Al crear un proyecto, rellenar automáticamente el campo de carpeta
  de guardado con la ruta predeterminada. Permitir que el usuario la edite o
  seleccione otra carpeta si lo desea, sin exigir una selección manual para
  aceptar la ubicación predeterminada.

## Errores reportados en el chat — 16/10/2026


  Evidencia aportada por el usuario (traza íntegra):

  ```text
  Excepción no controlada: System.ArgumentException: El argumento 'picture' debe ser una imagen que puede utilizarse como Icon.
     en System.Drawing.Icon.Initialize(Int32 width, Int32 height)
  --- Fin del seguimiento de la pila de la ubicación anterior donde se produjo la excepción ---
     en System.Runtime.ExceptionServices.ExceptionDispatchInfo.Throw()
     en Python.Runtime.PythonException.ThrowLastAsClrException()
     en Python.Runtime.Dispatcher.TrueDispatch(Object[] args)
     en Python.Runtime.Dispatcher.Dispatch(Object[] args)
     en __System_Threading_ThreadStartDispatcher.Invoke()
     en System.Threading.ExecutionContext.RunInternal(ExecutionContext executionContext, ContextCallback callback, Object state, Boolean preserveSyncCtx)
     en System.Threading.ExecutionContext.Run(ExecutionContext executionContext, ContextCallback callback, Object state, Boolean preserveSyncCtx)
     en System.Threading.ExecutionContext.Run(ExecutionContext executionContext, ContextCallback callback, Object state)
     en System.Threading.ThreadHelper.ThreadStart()
  ```

  Verificación inicial: 16 regresiones (ocho fallaban antes de la corrección), constructor
  real de .NET, rutas de fuentes y extracción PyInstaller, ventanas nativas y
  ejecutables nuevos de LANCTL/LANIP con HICON. Suite completa sobre una copia
  de `a6fadc8` más la corrección: 1.029 pruebas y 643 subpruebas aprobadas;
  una prueba POSIX omitida en Windows. Se conservan las firmas existentes y
  los contratos del Core. Catálogo de errores regenerado y comprobado.


  El lector compartido migra ahora exclusivamente el objeto JSON vacío `{}`
  al esquema 1 mediante escritura atómica y bajo el lock del registro. No
  reescribe documentos versionados ni concede permisos, confianza o ejecución.
  Los documentos corruptos, no vacíos sin esquema o de versión desconocida
  siguen fallando con su origen; un fallo de escritura conserva el original.

  Verificación: 18 regresiones nuevas (seis fallaban antes), 87 pruebas
  relacionadas y 17 subpruebas aprobadas; arranque y recorrido nativo completo
  de LANIP con `{}` en datos temporales. Suite completa: 1.073 pruebas y 643
  subpruebas aprobadas, una omisión POSIX, cobertura del 68,0842 %. Conservadas
  las 37 firmas de funciones/métodos del gestor, sus eventos y 51 IDs/orígenes
  de error. Desbloqueadas las comprobaciones con datos antiguos de P34/P32 y
  satisfecha la dependencia de arranque de P46/P47. La reconstrucción y
  certificación de instaladores sigue dentro de la entrega/P32.

## Configuración inicial del instalador — 16/10/2026

- [x] **P46.** Permitir elegir si se instalan los plugins predeterminados del
  programa, con selección individual opcional. Adaptar el empaquetado y el primer
  inicio para respetar la elección, distinguir los recursos necesarios (como el
  tema base) de los plugins opcionales y conservar permisos, firmas y confianza
  del editor. Mantener las elecciones existentes al actualizar.
- [ ] **P48.** Corregir la distribución del completado Clink: incluir
  `packaging/clink/lanctl.lua` y sus instrucciones en el instalador Windows y en
  el ZIP portable. Detectar Clink y registrar automáticamente la carpeta de
  scripts con `clink installscripts` para el usuario correspondiente, tanto en
  la instalación como en el flujo de preparación del portable. Evitar registros
  duplicados al actualizar y retirar el registro de la instalación al
  desinstalar, sin afectar otras carpetas de Clink. Verificar el contenido de
  ambos paquetes y el completado real de los seis ejecutables en CMD con Clink;
  mantener la validación del Lua frente a los parsers de la versión distribuida.
  **Implementado y probado:** CMD/Clink 1.9.34 real, seis launchers, registro
  repetido, retirada y rutas con espacios/acentos; corregida decodificación UTF-8.
  Resta la desinstalación elevada realizada desde otra cuenta.

## Monitorización simultánea con LANIP — 16/10/2026

- [x] **P49.** Añadir a LANMON una TUI de logs en tiempo real que pueda
  permanecer abierta en una terminal mientras se controla y modifica el
  inventario desde la de LANIP. Reutilizar el seguimiento incremental del
  log común, con actualización automática, colores por nivel, filtros, pausa
  y navegación del historial; conservar el origen de los eventos y limitar el
  uso de memoria. Añadir un botón en la de LANIP para abrir este visor en
  otra terminal, tanto desde fuentes como desde los ejecutables instalados y
  portables. Cerrar el visor no debe cerrar LANIP ni interrumpir sus tareas.
  Distinguir el log operativo de las auditorías VLF y explicitar su cobertura;
  verificar que las operaciones registradas desde la aparecen en directo.

## Puente externo MCP con ChatGPT y Codex — 16/10/2026

- [ ] **P50.** Diseñar e implementar un plugin puente externo MCP usable desde
  ChatGPT y Codex, sin incorporar un chat dentro de LANCTL. Exponer herramientas
  estructuradas para consultar proyectos, inventario, tareas y errores mediante
  lenguaje natural. Detectar las sesiones y el proyecto abierto; si hay varias
  sesiones o proyectos, permitir seleccionar explícitamente el contexto.
  Consultar el estado de trabajo de la sesión, incluidos los cambios sin guardar,
  distinguiéndolos de los datos persistidos en el VLF sin forzar su guardado.
  Contemplar cambios de proyecto, cierre de sesión y revisiones del estado para
  evitar presentar datos obsoletos como actuales. Definir y verificar la conexión
  externa y autenticación correspondientes para ChatGPT y Codex.
  La primera fase será de consulta
  y diagnóstico, incluyendo la preparación de borradores de incidencias con
  versión, origen, contexto y evidencia seleccionada, revisables y exportables
  por el usuario. No incluir conexión, sincronización ni publicación en GitHub.
  Definir contratos versionados y permisos por capacidad. Excluir
  credenciales de las respuestas y permitir seleccionar o anonimizar los datos
  incluidos en informes. Ampliar después el control por lenguaje natural con
  operaciones validadas por los servicios compartidos del Core, respetando
  transacciones, bloqueos, auditoría y coordinación con las interfaces abiertas.

## Avisos de actualizaciones estables — 16/10/2026

- [x] **P51.** Añadir una comprobación de actualizaciones en las Releases del
  repositorio oficial de GitHub, con aviso automático en segundo plano y botón
  «Buscar actualizaciones» en ajustes. Ofrecer únicamente versiones estables
  publicadas superiores a la instalada; excluir borradores y prereleases y
  determinar la estabilidad por el canal de publicación, respetando las reglas
  de `stable/VERSION` incluso cuando exista un sufijo histórico. Comparar
  versiones semánticamente, sin confundir orden de publicación con versión
  superior. Mostrar versión instalada/disponible, novedades y enlace de descarga,
  con opción de recordar más tarde. Limitar las comprobaciones automáticas
  (como máximo una al día), sin bloquear el arranque ni el uso si falla la red.
  No descargar, ejecutar instaladores ni instalar actualizaciones automáticamente.

## Reportes de errores desde LANMON — 16/10/2026

- [x] **P52.** Centralizar en LANMON la recopilación y preparación de reportes
  de errores. Al detectar un error, mostrar una ventana emergente con resumen
  y acciones para ver detalles, preparar el reporte o cerrar; agrupar errores
  repetidos para evitar una sucesión de ventanas. Añadir en la barra inferior
  de información de las un botón de texto «Report a bug», con el mismo
  estilo y comportamiento visual que el botón «CLI», que permita informar
  también de problemas sin error registrado. Ambas entradas abrirán el mismo
  flujo de reporte gestionado por LANMON.
  Preparar un borrador editable con descripción, pasos de reproducción,
  resultado esperado, versión de LANCTL y del sistema, aplicación/interfaz,
  código y origen del error, fecha, sesión/tarea relacionada, versiones de
  plugins y fragmentos de logs pertinentes. Mostrar una vista previa de los
  datos y logs antes de abrir el formulario de incidencias del repositorio
  oficial en GitHub, con selección/exclusión de datos y anonimización de
  información privada; excluir credenciales y no adjuntar proyectos completos
  por defecto. Abrir el formulario con el resumen rellenado y permitir exportar
  un diagnóstico adjuntable para logs extensos; el usuario revisará y publicará
  la incidencia en GitHub. Mantener esta función independiente del puente MCP
  de P50, que continúa sin conexión con GitHub.

## Barra inferior y actividad centralizada en LANMON — 16/10/2026

- [x] **P53.** Retirar la fecha y hora (TIME/DATE) de la barra inferior de
  información de la de LANCTL mostrada por el usuario. Trasladar el visor
  «Actividad» de esa barra al launcher LANMON, conservando el acceso a los
  mensajes de actividad de LANCTL. Actualmente son mensajes locales en memoria
  de la (hasta 100), distintos del historial compartido y de los eventos de
  monitorización que ya muestra LANMON: definir su transporte y conservación
  para que el traslado no pierda información ni mezcle sus orígenes.
  Coordinar el visor con P49. Revisar el impacto en las interfaces CLI/TUI y
  conservar sus comandos, consultas de logs e historial y contratos públicos;
  retirar el reloj visual no elimina las marcas de tiempo de los registros.
  Verificar actividad entre procesos, selección de proyecto/sesión y cierre de
  ventanas, además de las regresiones relacionadas de, CLI y TUI.

- [x] **P54.** Añadir accesos de texto «Web», «GitHub» y «Referencia» a la
  barra inferior de información de LANCTL, con estilo coherente con «CLI»,
  apertura en el navegador del sistema y distribución adaptable al ancho.
  Exponer también `lanctl -web`, `lanctl -github` y `lanctl -reference`,
  utilizables desde terminal y las consolas CLI/TUI, para abrir respectivamente
  `https://cctrgy.github.io/lanctl/`, `https://github.com/CctrGy/LANCTL` y
  `https://cctrgy.github.io/lanctl/reference/`. Mostrar asimismo la URL completa
  en la salida, clicable con el ratón en terminales compatibles mediante
  hipervínculos de terminal y/o su detección nativa de URLs; mantener texto
  legible en terminales sin soporte y en salida redirigida. Compartir las rutas
  entre y CLI/TUI, verificar el comportamiento desde los ejecutables
  instalados y portables y actualizar ayuda, referencias CLI/web y completado
  Clink al incorporar estas opciones.

## Correcciones visuales de Topología LANWIRE — 17/10/2026

Implementadas en fuentes el 17/10/2026. La evidencia de comprobación y
sus límites se documentan en `docs/BACKLOG-VERIFICATION.md`.

- [x] **P55.** Sustituir la distribución en cuadrícula de los elementos
  conectados por una organización automática basada en sus conexiones reales.
  Evaluar un trazado jerárquico o de grafos por componentes que reduzca cruces,
  solapamientos y recorridos innecesarios, respete tamaños y puertos de cada
  equipo y maneje ramificaciones y ciclos. Reservar la cuadrícula para los
  elementos sin conexiones establecidas, separados del conjunto conectado.
  Conservar el movimiento manual y permitir reorganizar explícitamente.
  Validar con router, switches, paneles, tomas y suministro externo, además de
  componentes independientes: ningún equipo debe quedar tapado y las
  conexiones deben poder seguirse visualmente. No prometer un óptimo global:
  priorizar una distribución legible y reproducible.

- [x] **P56.** Corregir el anclaje visual de los cables a los elementos y sus
  puertos. En la captura del «Switch Rack» la línea termina fuera de la tarjeta,
  dejando un hueco en lugar de llegar a la conexión correspondiente. Revisar
  coordenadas, dimensiones y capas al desplazar nodos, aplicar zoom, redimensionar
  la ventana o desplazar la lista interna de puertos. Cuando el puerto quede
  oculto, mostrar un anclaje de borde identificable sin dejar extremos flotantes.
  Verificar también varios cables por equipo y enlaces seleccionados.

- [x] **P57.** Mejorar las etiquetas de los cables en Topología: el trazado
  no debe atravesar el nombre ni los extremos mostrados. Separar texto y línea,
  usar fondo/contraste acorde con grafito y lima y evitar colisiones con nodos
  y otras etiquetas. Mantener legibilidad según el zoom; si se abrevia el texto,
  permitir consultar el nombre y los extremos completos al señalar o seleccionar
  el cable. Comprobar nombres largos, cables próximos y distintos niveles de zoom.

- [x] **P58.** Optimizar automáticamente la distribución visual de los puertos
  de los switches. Adaptar filas, columnas, separación y tamaño de la tarjeta
  al número de puertos y a sus conexiones, coordinándolo con P55/P56 para
  facilitar el seguimiento de los cables y reducir cruces. Mantener etiquetas
  legibles y distinguir puertos libres y ocupados, sin cambiar sus nombres,
  numeración, identidad ni conexiones almacenadas por reorganizar su dibujo.
  Comprobar switches de 5, 12, 24 y 48 puertos, con distintas ocupaciones,
  tamaños de ventana y niveles de zoom; evitar recortes y scroll interno que
  oculte los puntos de conexión cuando sea posible.

- [x] **P59.** Trasladar la acción de conectar cables a la ventana de datos del
  propio elemento, en la pestaña de puertos/conexiones. Pulsar un puerto en el
  lienzo de Topología no debe sugerir ni iniciar una conexión: debe conservar
  la interacción de selección del elemento, y el doble clic abrir sus datos.
  Desde esa ventana se elegirá explícitamente el puerto y el cable compatible,
  mostrando ocupación y extremos existentes. Mantener las validaciones reales
  de compatibilidad y disponibilidad. Verificar que seleccionar, arrastrar y
  abrir un elemento desde el área de sus puertos no abra formularios de conexión
  inesperados ni cambie enlaces; comprobar el flujo de conexión desde sus datos.

- [x] **P60.** Representar los racks como contenedores de ubicación y filtros
  de Topología, sin dibujarlos como equipos de red independientes. Agrupar
  visualmente dentro de cada rack los elementos que ya tengan esa ubicación;
  distinguir los equipos sin rack asignado. Ofrecer «Todos los racks», selección
  de un rack y «Sin rack», manteniendo su registro editable en el inventario.
  Coordinar la distribución automática de P55 con las fronteras visuales de
  los contenedores para que no coloque fuera de ellos los equipos que contienen.

- [x] **P61.** Conservar y representar las conexiones entre equipos de distintos
  racks: la pertenencia física no limita la conectividad ni convierte el rack
  en extremo del cable. En la vista global, dibujar los enlaces cruzando los
  límites de sus contenedores y anclados a los puertos reales. Al filtrar un rack,
  señalar las conexiones salientes y su destino externo, con acceso para
  centrar/ver el equipo o rack de destino; no ocultarlas silenciosamente ni
  presentar un enlace existente como desconectado. Comprobar dos o más racks,
  equipos sin rack, enlaces internos y entre racks, filtros y zoom, sin alterar
  ubicaciones o conexiones almacenadas. Coordinar con P55, P56 y P60.

- [x] **P62.** Añadir dos niveles de visualización de Topología: «Interior del
  rack» y «Vista general de racks». La vista interior muestra los equipos,
  puertos y cables del rack elegido, conservando sus conexiones salientes (P61).
  La exterior representa cada rack como un contenedor contraído con su nombre
  o identificador (A, B, C…), y muestra sus enlaces hacia otros racks, equipos
  externos o suministros, siguiendo el esquema aportado por el usuario.
  Los puntos de entrada/salida del contenedor resumen extremos reales de sus
  equipos: no crean puertos físicos ni conexiones propias del rack. Los enlaces
  internos quedan disponibles al entrar en él. Permitir entrar mediante doble
  clic o acción explícita y volver a la vista general conservando posición,
  zoom y filtros; mostrar claramente el nivel y rack actuales. Ambas vistas
  deben representar el mismo inventario cargado, sin duplicar registros.

- [x] **P63.** Hacer legible la vista general con numerosos racks y conexiones
  en malla. El trazado debe admitir ciclos, enlaces paralelos y múltiples
  destinos, sin imponer una estructura de árbol ni reducirla a cinco líneas.
  Ofrecer agrupación visual desplegable de cables entre los mismos contenedores,
  indicando su cantidad y permitiendo consultar cada cable y sus extremos.
  Distinguir medios como fibra y cobre mediante etiquetas/leyenda además del
  color, y permitir filtrar, buscar, enfocar un rack y resaltar sus conexiones.
  Coordinar distribución, rutas y etiquetas con P55/P57/P60/P61/P62; mantener
  zoom, desplazamiento y minimapa para instalaciones grandes. Verificar racks
  A–G y escenarios de mayor tamaño, conexiones cruzadas, paralelas y salidas
  externas, sin perder ni inventar enlaces al agrupar, filtrar o cambiar de nivel.


## Agrupación de armarios por CPD en LANRACK — 17/10/2026

Implementado en fuentes el 17/10/2026; comparte el inventario físico con LANWIRE.

- [x] **P64.** Incorporar en LANRACK la entidad CPD, como sala o conjunto con
  nombre propio que contiene uno o varios armarios rack. Permitir crear,
  consultar y editar el nombre, descripción y ubicación del CPD, asignar o
  retirar racks y trasladarlos entre CPD. Distinguir los racks sin CPD asignado.
  Cada rack tendrá como máximo un CPD físico; conservar su identidad, equipos,
  unidades y conexiones al cambiar la agrupación. Retirar un rack del grupo o
  eliminar el CPD no debe borrar armarios ni su contenido; ofrecer conservarlos
  sin asignación o trasladarlos. La creación puede prepararse sin racks, pero
  debe mostrar expresamente que el CPD está vacío.

- [x] **P65.** Utilizar la agrupación por CPD en las visualizaciones de LANRACK:
  lista de armarios agrupable y filtrable por CPD, vista general de la sala con
  sus armarios y vista detallada de cada rack con sus unidades y equipos.
  Permitir navegar CPD → rack → equipo y volver conservando el contexto, con
  búsqueda por nombre de CPD o rack y resumen de armarios, capacidad y ocupación
  calculado desde los datos reales. Mantener nombres naturales y la estética
  actual. Acordar los formatos visuales adicionales antes de implementarlos.

LANRACK será responsable de gestionar esta organización física; reutilizar el
inventario y los servicios compartidos para que LANWIRE pueda reflejarla sin
mantener grupos duplicados. Coordinar con P60–P63, conservando las conexiones
entre racks y entre CPD. Antes de persistir el nuevo modelo, definir esquema
versionado, validación y migración compatible de los racks existentes, que
seguirán disponibles sin CPD asignado. Comprobar CPD con uno y varios racks,
nombres repetidos con identificadores distintos, cambios de pertenencia y
conservación de equipos y enlaces. La migración conserva los registros existentes y no modifica conexiones.

## Dimensiones de armarios rack — 17/10/2026

- [x] **P66.** Corregir la altura de los armarios rack para admitir únicamente
  valores enteros entre **4 y 52 U**, ambos incluidos; rechazar cualquier valor
  fuera del rango en creación y edición mediante validación compartida. Añadir
  como propiedad independiente de cada rack el **ancho de montaje en pulgadas**,
  limitado a **10, 19, 21 o 23**. Ambas dimensiones serán editables en **LANRACK**
  y visibles como datos en **LANWIRE**, con representación coherente en ** y
  TUI**. No confundir el ancho físico con la anchura visual de paneles o columnas.
  Persistirlas en el inventario físico compartido y el proyecto, sin duplicar
  datos por launcher; coordinar con P60–P65. Definir esquema versionado y
  tratamiento compatible de racks existentes sin ancho o con alturas fuera
  del nuevo rango: señalar los casos que requieran corrección, sin truncar,
  asignar dimensiones ni eliminar equipos silenciosamente. Impedir reducir
  la altura si deja equipos fuera del armario y conservar ubicaciones y enlaces.
  Verificar los límites 4/52 U, el rechazo de 3/53 U y valores no enteros, las
  cuatro anchuras admitidas y el rechazo de otras medidas; comprobar guardado,
  reapertura y consistencia entre launchers e interfaces.


## Actualizaciones de herramientas propuestas por Dependabot — 17/10/2026

Estas ramas son propuestas automáticas de mantenimiento de dependencias Python
(`pip`), dirigidas a `main`. Los números corresponden a las herramientas, no a
versiones de LANCTL. En la revisión del 17/10/2026 ambas pull requests están
abiertas y pendientes de integración; cada una modifica únicamente su versión
fijada en el grupo opcional `dev` de `pyproject.toml`.

- [x] **P67.** Revisar e integrar, si supera las comprobaciones, la actualización
  de **Coverage 7.10.6 → 7.16.2**, propuesta en la rama
  `dependabot/pip/coverage-7.16.2` mediante la
  [PR #23](https://github.com/CctrGy/LANCTL/pull/23). Coverage mide las líneas y
  ramas de código ejercitadas por las pruebas. Ejecutar la suite con cobertura,
  comparar los resultados y revisar posibles diferencias en su cálculo, sin
  rebajar el umbral exigido para aceptar la actualización.

- [x] **P68.** Revisar e integrar, si supera las comprobaciones, la actualización
  de **Ruff 0.16.2 → 0.17.0**, propuesta en la rama
  `dependabot/pip/ruff-0.17.0` mediante la
  [PR #25](https://github.com/CctrGy/LANCTL/pull/25). Ruff realiza análisis
  estático y comprueba el formato de Python. Revisar sus cambios incompatibles,
  ejecutar `ruff check` y `ruff format --check` con la versión propuesta y
  evaluar cualquier modificación necesaria conservando la compatibilidad con
  las versiones Python admitidas por el proyecto.


Son herramientas de desarrollo y CI: estas propuestas no añaden funciones al
programa, no representan versiones instalables alternativas y no cambian por sí
solas el número de versión de LANCTL. La integración se realizará en `main`
cuando se valide cada propuesta; las ramas estables, tags e instaladores ya
publicados conservarán su contenido original.


## Cierre de interfaz coordinado — 17/10/2026

P35, P46, P49, P51–P54 y P66 «Dimensiones» quedan implementados y
verificados localmente junto con sus adaptadores de escritorio. La evidencia
está en `docs/BACKLOG-VERIFICATION.md`. P45 tiene imágenes reales incorporadas;
el usuario comprobó las cinco opciones en Setup y confirmó que se ven completas
y distintas. La revisión visual es humana, sin captura automatizada. P47 enlaza
ICMP/ARP a interfaz/CIDR real y conserva el reintento; faltan otros transportes
y certificación con varias NIC. P48 ya pasa con CMD/Clink real y conserva la
certificación de desinstalación por otra cuenta. P32 registra la instalación
limpia de Windows y Linux amd64/arm64 por commit; el acceso externo sigue abierto.
P34, P40/P42 y P50 no se consideran completados por estas mejoras visuales:
AUDITOR continúa su trabajo interno por separado tras el paquete comprobado.
Los puertos de las skins permanecen decorativos y los datos se comparten entre
LANRACK y LANWIRE sin duplicar inventarios.

## Configuración editable según interfaz — 17/10/2026


## Explicación del servicio LANMON en el instalador — 17/10/2026


  **Avance 21/10:** texto, explicación con altura calculada y selección Standard
  implementados; regresión de componentes correcta e Inno compila el Setup.
  Sigue pendiente revisar visualmente el recorrido nativo y cambios de tipo.

## Asistente de instalación por pasos — 17/10/2026

- [ ] **P71.** Reorganizar las opciones del instalador en cinco páginas de
  configuración, respetando este orden y coordinando P45–P47 y P70. Son pasos
  de opciones dentro del asistente; conservar las pantallas necesarias de
  destino, progreso y finalización sin repetir selecciones.


  Al finalizar, conservar las opciones de abrir LANIP y realizar el primer
  escaneo de P47. Verificar avanzar/retroceder sin perder elecciones, recorrido
  estándar y avanzado, actualización conservando preferencias y correspondencia
  entre lo elegido y lo realmente instalado/configurado. Esta entrada define
  el flujo pendiente; no supone que las nuevas páginas estén implementadas.


## Desinstalación completa de LANCTL — 17/10/2026

- [ ] **P72.** Hacer que la desinstalación elimine los componentes y datos
  propios de LANCTL, incluida la carpeta **Documentos/LanCTL** con sus proyectos
  y archivos, además de ejecutables, plugins, preferencias, configuración,
  bases, credenciales, registros, cachés, temporales y copias de seguridad
  gestionadas por la aplicación. Mostrar en el desinstalador que la eliminación
  completa incluye proyectos y credenciales y no conserva datos para reinstalar.
  Resolver Documentos mediante la carpeta conocida de Windows, contemplando
  redirección a OneDrive y ubicaciones heredadas. Inventariar también los datos
  de usuario y servicio en ProgramData, LocalAppData y otras rutas propias
  realmente utilizadas, sin asumir que todas pertenecen a la cuenta elevada.
  Detener y retirar servicios y procesos de LANCTL; eliminar sus accesos
  directos, entrada propia del PATH, registro Clink, reglas de firewall y
  registros del sistema creados por la instalación. Coordinar con P48 y P71.
  Utilizar un inventario de instalación y validar cada ruta absoluta antes de
  borrar recursivamente; no seguir enlaces o redirecciones fuera del destino
  previsto ni borrar carpetas compartidas o archivos ajenos por su nombre.
  Las ubicaciones personalizadas requieren identificar los recursos propios,
  sin vaciar indiscriminadamente el directorio elegido por el usuario.
  Contemplar errores de permisos y archivos bloqueados y comunicar cualquier
  resto que no se haya podido retirar. No prometer borrar copias externas,
  históricos de Windows/OneDrive o datos de otras cuentas sin acceso autorizado.
  Separar desinstalación definitiva de actualización: actualizar debe conservar
  los datos y preferencias existentes. Verificar instalación/desinstalación y
  reinstalación limpia, carpetas heredadas, servicio, cuenta distinta y rutas
  personalizadas, comprobando ausencia de restos propios y conservación de
  contenido ajeno.
  **Base de inventario (04/11):** el instalador Linux registra cada acceso y
  archivo de completado que escribe, con raíz, ruta relativa y SHA-256. Un
  planificador compartido solo clasifica archivos registrados sin cambios dentro
  de raíces proporcionadas por el llamador; conserva modificados/ajenos y rechaza
  rutas inseguras/enlaces. No ejecuta borrados ni constituye desinstalación completa.
  Pendientes inventario Windows/datos/proyectos, coordinación de servicios,
  confirmación y ejecución con revalidación frente a carreras.
  La escritura de accesos/completado Linux ahora conserva archivos ajenos o
  modificados por el usuario, en vez de sobrescribirlos/adoptarlos en actualización;
  solo actualiza recursos registrados intactos o contenido idéntico al generado.
  El manifiesto se lee con límite de 1 MiB/4.096 archivos y rechaza huellas
  inválidas, duplicados y JSON excesivo. La capacidad se verifica antes de
  escribir el recurso; deseleccionar completado ya no lee todo el archivo ajeno.

## Sincronización global de proyecto — 18/10/2026


## Inicio gráfico sin consola adicional — 17/10/2026


## Elementos interiores, de entorno e independientes de racks — 18/10/2026

- [x] **P74 · Implementado en fuentes y verificado.** Incorporar la clasificación de elementos físicos mediante
  `location.rack`, `location.in_rack` y `location.unit`, distinguiendo:
  **interior del armario** (`rack` con ID existente, `in_rack: true`, `unit`
  entero desde 1 hasta la altura del rack); **entorno dependiente del armario**
  (`rack` con ID existente, `in_rack: false`, `unit: 0`); e **independiente**
  (`rack: null`, `in_rack: false`, `unit: 0`), como CM-00 en el caso del usuario.
  Un switch rackmount o patchpanel pertenece al interior; las tomas de pared
  atendidas por ese rack pertenecen a su entorno, conservando su conexión al
  puerto concreto del patchpanel. La pertenencia y el cableado son relaciones
  independientes: asignar un rack no crea conexiones, y un elemento independiente
  puede conectarse a equipos de un rack sin pertenecer a su entorno.
  Editar esta clasificación mediante servicios compartidos y representarla
  coherentemente en LANRACK y LANWIRE y TUI: interiores en la elevación,
  elementos de entorno alrededor del armario e independientes fuera de los
  grupos de rack. Conservar identidades, puertos y conexiones al reclasificar,
  filtrar o cambiar de vista; mantener visibles o consultables los enlaces
  entre racks, entornos e independientes. Coordinar con P60–P66 y la agrupación
  por CPD, sin confundir dependencia de un rack con pertenencia a una sala.
  Validar combinaciones, existencia del rack, capacidad y solapamientos según
  la altura ocupada por cada elemento; las posiciones empiezan en U1 aunque
  la altura permitida del armario sea de 4–52 U. Persistir en el inventario y
  proyecto compartidos con esquema versionado y migración compatible: una
  posición antigua válida puede identificar montaje interior, pero una
  asociación sin posición definida requiere revisión y no debe convertirse
  silenciosamente en elemento de entorno. Verificar las tres situaciones,
  reclasificación y cambio de rack, guardado/reapertura y conservación de enlaces
  reales, incluidos toma-patchpanel y CM-00 conectado sin rack asignado.

## Acceso a LANCTL desde la barra de los launchers — 18/10/2026

- [ ] **P75.** Añadir un botón de texto **«LANCTL»** en la barra inferior de
  información de las de LANIP, LANWIRE, LANRACK, LANACCESS y LANMON, con
  estilo coherente con los accesos de esa barra. Abrir desde él la interfaz
  principal de LANCTL para poder iniciar cualquier otro launcher, incluso
  cuando la aplicación actual se haya abierto directamente desde un acceso
  externo. Si LANCTL ya está abierto, enfocar su ventana cuando sea posible
  sin crear duplicados innecesarios. Conservar el contexto del proyecto al
  abrirlo y no guardar, descartar cambios ni cerrar el launcher de origen
  implícitamente; respetar las políticas explícitas de apertura/cierre del
  programa. Utilizar los mecanismos compartidos de lanzamiento y coordinación,
  manteniendo el arranque gráfico sin consola adicional de P73. Verificar los
  cinco launchers, LANCTL abierto y cerrado, proyectos distintos en varias
  sesiones, cambios sin guardar e instalación/portable. Esta entrada corresponde
  a las barras; no introduce preferencias gráficas en CLI/TUI (P69).

## Colocación y bandejas en LANRACK — 18/10/2026

- [x] **P76 · Implementado en fuentes y verificado.** Permitir seleccionar un elemento en LANRACK y moverlo a otra
  posición U del armario mediante una acción explícita de reubicación. Mostrar
  la posición actual y los destinos disponibles y validar el movimiento antes
  de persistirlo, sin cambiar identidad, puertos ni conexiones. Gestionar las
  posiciones desde LANRACK y reflejarlas en LANWIRE y TUI; coordinar con
  P66 y P74 y utilizar servicios compartidos y actualización transaccional.

- [x] **P77 · Implementado en fuentes y verificado.** Completar la edición y representación de elementos que ocupan
  varias unidades U consecutivas. Conservar y unificar el cálculo de altura
  ocupada ya existente, evitando un segundo campo o cálculo incompatible.
  Permitir indicar la altura del elemento además de su unidad de inicio;
  representar toda su extensión y reservar esas posiciones. Rechazar alturas
  no enteras o menores que 1, solapamientos y colocaciones que excedan la
  altura del armario (4–52 U), tanto al crear como al mover o redimensionar.
  Verificar elementos de 1 U y varias U, límites y cambios concurrentes.


## Error al finalizar un escaneo de red — 18/10/2026


  ```text
  'idf'
  ID: 0e4FDE31E6
  ```


  **Cierre 21/10:** reproducido tras editar IDF/IP: el historial aceptaba esos
  campos pero no generaba sus etiquetas ni los restauraba al deshacer. Corregidas
  etiquetas, deshacer/rehacer y comprobación bajo locks. Regresión de edición,
  escaneo, guardado, reapertura y deshacer/rehacer. También corregida la paleta
  IDF de filas inactivas (fallo independiente). 42 pruebas relacionadas pasan.

## Errores al cerrar LANIP guardando o descartando cambios — 18/10/2026

- [x] **P80 · Corregido en fuentes.** Revisar el cierre de la ventana de LANIP al elegir descartar
  los cambios sin guardarlos. El usuario informa de este mensaje durante esa
  acción; pendiente de reproducción y diagnóstico:

  ```text
  no se puede reemplazar un workspace con cambios pendientes mientras otra sesión utiliza el proyecto; guarda o cierra esa sesión


  **Ampliación del reporte:** al intentar cerrar LANIP eligiendo guardar los
  cambios también aparece un error. En este caso el usuario aporta únicamente:

  ```text
  ID: 0e4FDE31E6
  ```

  No se ha aportado un mensaje descriptivo para el caso de guardar ni confirmado
  si los cambios llegaron a persistirse o la ventana se cerró. Investigar ambas
  rutas por separado y comprobar guardado efectivo y reapertura del proyecto;
  el código e ID comunes no demuestran que tengan la misma causa.

  El mensaje indica otra sesión usando el proyecto, pero el reporte no confirma
  qué otras ventanas o sesiones estaban abiertas, ni si LANIP llegó a cerrarse.
  Revisar la coordinación de sesiones y el tratamiento del workspace al
  descartar durante el cierre. Definir el alcance del descarte cuando existen
  cambios compartidos y permitir un cierre coherente sin guardar implícitamente
  ni perder cambios de otras sesiones. Comprobar una y varias sesiones, cambios
  pendientes, guardar/descartar/cancelar y conservación del proyecto. Registrar
  por separado de P79: ambos reportes muestran el mismo origen, código e ID,
  pero mensajes y acciones distintos; revisar también la trazabilidad del
  origen real sin asumir que comparten causa. Si se modifican puntos de error,
  regenerar y comprobar el catálogo mediante `tools/generate_error_catalog.py`.

  **Cierre 21/10:** descartar cierra esta ventana y conserva cambios si otra
  sesión usa el proyecto; en exclusiva restaura el VLF. El diálogo explica
  ese alcance. La resuelve el cierre; el envoltorio CLI no repite el
  guardado, evitando guardar otro proyecto seleccionado justo después desde
  otra sesión. Se comprueban las dos decisiones con esa carrera real simulada.
  Pasan nueve combinaciones guardar/descartar/cancelar y sesiones compartidas,
  además de fallo de guardado sin cierre y la prueba de diálogo en navegador.
  El caso de guardar tras editar IDF queda cubierto por la regresión P79;
  no se atribuyen a esa causa errores distintos sin su diagnóstico.

## Simplificación de LANRACK y edición desde las vistas — 18/10/2026


- [x] **P82 · Completado en fuentes — 20/10/2026.** Hacer que todas las interfaces de visualización de datos permitan
  también editar los datos gestionables que presentan, para reducir la necesidad
  de abrir y alternar ventanas. Aplicar este criterio transversal al revisar
  las vistas existentes, incluidos LANRACK y LANWIRE; no depender de abrir otro
  launcher para editar un elemento mostrado. Reutilizar los servicios compartidos,
  validaciones y permisos, manteniendo como solo lectura los valores derivados
  o internos que no sean editables. Conservar selección y contexto al editar,
  reflejar los cambios en las demás vistas y verificar persistencia y reapertura.
  Coordinar con P69 y P76–P78, sin duplicar inventarios ni reglas de negocio.
  **Alcance LANRACK/LANWIRE completado — 18/10/2026:** edición desde la ficha,
  ubicación, altura, bandejas, puertos/conexiones y dimensiones del rack;
  refresco entre vistas y persistencia verificados. P76–P78 quedan resueltos.
  **Alcance transversal completado — 20/10/2026:** LANMON permite editar
  identidad e IP y pertenencias a grupos existentes; LANACCESS edita el usuario
  conservando el secreto, con rotación explícita y confirmación. La extracción
  previa REF-P82-inventario comparte las reglas de LANIP sin retirar su API.
  Se conservan selección y filtros; las revisiones y la guarda P88 rechazan
  formularios obsoletos o de otro proyecto. Grupos protegidos, datos derivados,
  registros internos y permisos remotos mantienen sus restricciones.
  LANIP, LANCTL y CLI/TUI se revisan con sus editores/acciones ya existentes.
  P69 sigue separado como revisión del catálogo de preferencias.
  **Verificado:** 1.344 pruebas y 645 subpruebas correctas, una omisión POSIX;
  cobertura 70,6906 % y 1.292 firmas públicas conservadas. Falta entrega compilada.

## Barras inferiores sin reloj — 18/10/2026

- [x] **P83 · Completado en fuentes — 21/10/2026.** Retirar el reloj de hora actual que el usuario sigue viendo en
  las barras inferiores de algunos launchers. Completar el alcance visual de
  P53 comprobando LANCTL, LANIP, LANWIRE, LANRACK, LANACCESS y LANMON, incluidos
  los arranques directos. Conservar las marcas de tiempo de logs y eventos.
  Coordinar la barra con P88 «Sincronización global de proyecto» y P75 para
  mostrar el nombre del proyecto y los accesos correspondientes sin reloj,
  con disposición legible al redimensionar la ventana.
  **Verificado:** reloj retirado de la plantilla común de LANWIRE/LANRACK/
  LANACCESS/LANMON y sus prototipos; LANCTL y LANIP ya no lo mostraban.
  Proyecto, navegación y refresco de datos conservados. Ocho regresiones nuevas
  comprueban los seis pies, tamaños 1440×900 y 800×600, y fechas/horas de logs,
  actividad, incidencias y eventos. Suite completa: 1.352 pruebas y 645 subpruebas
  correctas, una omisión POSIX; cobertura 70,6906 %. Falta entrega compilada.

## Acciones de creación en LANWIRE — 18/10/2026


## Doble clic sin datos del elemento en LANWIRE — 18/10/2026


  **21/10:** doble clic abre datos también en racks; «Ver interior del rack»
  queda como acción contextual explícita. Verificados OTG, switch, tomas y
  rack en navegador con API real. Falta contrastar el instalable que originó
  la captura y entregar el nuevo; no se confunde fuente actual con binario.

## Visibilidad de nombres de cables en LANWIRE — 18/10/2026

- [x] **P86 · Implementado y verificado.** Añadir al diagrama de flujo/topología de LANWIRE un botón
  para alternar entre «Ocultar nombres de cables» y «Mostrar nombres de cables».
  Aplicarlo a las etiquetas de los cables del diagrama, manteniendo visibles
  los enlaces y sin modificar nombres ni datos del inventario. Indicar claramente
  el estado y permitir recuperar los nombres con la misma acción. Conservar la
  elección al refrescar la vista durante la sesión y verificar la alternancia
  con distintos niveles de zoom, selección y edición de elementos, sin perder
  conexiones ni alterar la disposición del diagrama.

## Tamaño visual de las tomas de pared en LANWIRE — 18/10/2026


## Estado de los cambios de elementos solicitados — 18/10/2026


Actualización del orden — 22/10/2026: P81, P89, P82, P83, REF-P84, P84,
P79/P80 y P86/P87 completados en fuentes. P85, P70 y P73 tienen corrección
en fuentes y comprobación automatizada; conservan su verificación nativa pendiente.
REF-P34-runtime, REF-P84-save-modes y REF-P84-session también quedan completadas en fuentes.
REF-P69-settings, REF-P69-remote-lifecycle y P69 quedan completadas.
Sigue REF-P34-migration para la adopción del runtime y el estado
global de P34.
La publicación estable sigue su propia validación y no se declara completada
con estos cambios.

Validación del bloque del 18/10: 1.313 pruebas + 645 subpruebas correctas,
una prueba POSIX omitida en Windows, cobertura combinada 70,5093 %, 283 firmas
públicas conservadas y controles de calidad correctos. Pendientes de entrega:
CI de GitHub y compilación/validación de instalables con estas fuentes.

## Cierre P81/P89 — 20/10/2026


## Cierre P82 — 20/10/2026

Dependencias revisadas: P76–P78 y P88 disponibles; extracción
REF-P82-inventario completada antes de ampliar LANMON. Se conservan contratos,
permisos y formatos persistentes. La edición desde las demás vistas queda
verificada con servicios reales, dos editores simultáneos, cambio de proyecto,
cancelación, selección/filtros, guardado/reapertura y navegador Edge.

Suite completa final: **1.344 pruebas y 645 subpruebas correctas**, una omisión
POSIX en Windows, **274,35 s**, cobertura **70,6906 %**. Sin cambios ni bajas
en **1.292 firmas públicas** de 283 archivos respecto al inicio de P82.
Ruff/formato, referencias CLI/web, catálogo de 1.476 errores, higiene y
comprobación del diff correctos; Bandit sin hallazgos medios/altos.
Informe y evidencias: `BACKLOG-VERIFICATION.md`, sección P82.

Al cerrar P82 quedaban pendientes P69 y las demás tareas abiertas, empezando
en esta secuencia visual por P83, completado en el bloque siguiente.
La verificación de CI de GitHub sobre estas fuentes y la
reconstrucción/validación de instalables son posteriores. Se mantienen los
bloqueos de runtime de plugins y editor/firma oficial; no se declara una estable.

## Cierre P83 — 21/10/2026


Se añade `tests/test_launcher_footers.py` y se elimina una intermitencia de
`tests/test_errors.py`: un UUID aleatorio podía contener el secreto breve de
prueba `abc` y producir un falso positivo. Se fija el UUID de la prueba sin
debilitar sus aserciones ni cambiar el servicio de errores.

Suite completa final: **1.352 pruebas y 645 subpruebas correctas**, una omisión
POSIX en Windows, **296,51 s**, cobertura **70,6906 %**. Ruff/formato, sintaxis JS,
seguridad, higiene, referencias y catálogo de 1.476 errores correctos.
Detalles y evidencias en `BACKLOG-VERIFICATION.md`, sección P83.

Estado histórico anterior a la reanudación: **REF-P84** bloqueaba P84. P69 y los demás pendientes
mantienen su alcance. P88 conserva su verificación de selección y guardas de
contexto; no demuestra aislamiento ni persistencia del inventario físico.
Falta validar estas fuentes en CI remoto y reconstruir/probar los instaladores;
el ejecutable instalado no se ha actualizado. No se publica una versión estable.

## Incidencia del portátil — consulta ARP en Linux (28/10/2026)


Corrección en fuentes: consultar `ip -4 neigh show` en Linux también sin
interfaz explícita, con alternativa `arp -a` cuando no se fija adaptador.
Comandos ausentes, tiempos de espera y salidas fallidas se registran con origen
`LANCTL.Scanner.ARPTable`, sin abortar el escaneo ni perder sus detecciones.
Se conserva el adaptador seleccionado y el tratamiento de caché como evidencia
no activa. Verificación: 111 pruebas correctas de interfaces y CLI, incluyendo
regresiones de ausencia, timeout y código de salida fallido. Pendiente reconstruir
el instalable y validar en el portátil afectado.


Ajuste de creación rackmount (2026-11-10): campos reactivos por tipo, accesorios
(tapa ciega, ventilación, organizador, peine, regleta y SAI), altura en U donde
corresponde y selección interior/entorno con interior predeterminado. Se retira
Connection Type en la creación desde U. Evidencia en BACKLOG-VERIFICATION.md.

Creación desde una U: añadidos posición inicial editable, botones −/+ e intervalo
ocupado reactivo a la altura; se guarda la posición ajustada. Validación y evidencia
en BACKLOG-VERIFICATION.md (2026-11-10).

Creación de servidor (2026-11-10): desplegables de 1–6 puertos y 1–4 U;
posición e intervalo al final. Perfiles adicionales compatibles, sin cambiar
server.2ports. Evidencia en BACKLOG-VERIFICATION.md.

Bandejas (2026-11-10): menú para añadir existentes o crear contenido directamente,
filtrado de equipos pequeños y límite de altura frente a las U de la bandeja.
No se ha definido capacidad por anchura/profundidad o número de dispositivos.


## Reporte en programa instalado: LANIP no responde — 20/11/2026

- [ ] Registrar y revisar la incidencia comunicada por el usuario desde el
  programa instalado. Mensaje aportado:

  ```text


  Anotado únicamente para dejar constancia, según petición del usuario.
  Versión instalada, pasos previos, frecuencia y traza no aportados.
  Pendiente de diagnóstico; no se atribuye una causa ni se confirma relación
  con otras incidencias de bloqueo de LANIP. Este registro no implica una
  corrección ni una comprobación del ejecutable instalado.

  Diagnóstico posterior (20/11/2026): reproducido con el `lanip.exe` instalado
  y directorios temporales de datos/secretos. El proceso termina con código
  3762504530 y excepción Python.NET: `'TranslatedText' value cannot be
  converted to System.String`. El título de LANIP se entregaba al backend
  nativo como subclase de `str`. Corregido en fuentes convirtiendo el título
  traducido mediante `str(t(...))`, sin cambiar la clave ni las traducciones.
  Regresión: los puntos de entrada de escritorio deben entregar un título
  de tipo `str` exacto. Verificación: 64 pruebas de iconos, arranque, host y
  escritorio correctas; apertura/cierre real de LANIP desde fuentes en Windows
  con datos temporales, salida 0 y stderr vacío; Ruff y diff correctos.
  Pendiente reconstruir el instalable y verificar LANCTL → LANIP con ese build.
