# Trabajo pendiente de LANCTL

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

- [ ] **P139 · Media · Implementado en fuentes; validación nativa/entrega pendiente.**
  Cuatro tiradores permiten ampliar/reducir cada área verde por sus lados.
  Al ampliar, los bloques que colisionarían se desplazan en esa dirección,
  con sus elementos y propagación en cadena; los elementos propios conservan
  su posición. Los bloques fuera de la franja afectada permanecen intactos.
  La reducción respeta el espacio ocupado por los elementos propios.
  Flechas de teclado (Mayús para pasos mayores) y Escape para cancelar.
  Geometría visual y posiciones se guardan juntas en el JSON de P138 por vista;
  Reorganizar elimina explícitamente el tamaño manual. No cambia ubicaciones,
  cables, puertos ni inventario. Comparte algoritmo en áreas rack y CPD.
  **Verificación:** ocho pruebas de pizarra/layout correctas, con cuatro
  direcciones, empuje en cadena, reducción, cancelación, teclado, guardado GUI
  y reapertura VLF/navegador limpio; 24 regresiones relacionadas correctas.
  Captura Chromium inspeccionada. Pendiente Qt/instalables y revisión manual
  de CPD con topologías reales grandes; no se declara certificación nativa.

## Pizarra LANWIRE persistente dentro del proyecto — 12/11/2026

- [ ] **P138 · Media · Implementado en fuentes; validación nativa/entrega pendiente.**
  Guardar las posiciones de elementos y la cámara (desplazamiento/zoom) en JSON
  dentro del proyecto, para recuperarlas en la siguiente visualización y en
  otro ordenador. Se usa diagramLayouts versionado dentro de
  **devices/physical.json del VLF**, separado por vista interior/exterior y
  rack/CPD, sin almacenar rutas del ordenador. La edición actualiza el workspace
  y sigue la política de guardado del proyecto; Guardar/cambio/cierre GUI esperan
  la cola de posiciones. Sin proyecto permanece el comportamiento local.
  Escrituras atómicas y control de revisión por vista; datos corruptos,
  excesivos o cambios concurrentes se rechazan sin reemplazar la distribución.
  La geometría del contenedor se adapta a posiciones guardadas y ya no las
  recoloca al cargarlas. JSON antiguo sin este campo sigue admitido; las
  posiciones locales anteriores pueden servir de punto inicial.
  **Verificación:** prueba de JSON/VLF/reapertura, conflictos y dato inválido;
  navegador nuevo con localStorage vacío recupera posiciones y zoom tras guardar
  por la acción GUI real. Cuatro pruebas de pizarra/layout correctas y 62
  regresiones correctas (tres omitidas). Pendiente Qt/instalables, entrega y
  matriz completa de varias ventanas/permisos/vistas.

## Distribución automática legible en la pizarra LANWIRE — 12/11/2026

- [ ] **P137 · Media · Implementado en fuentes; validación nativa/entrega pendiente.**
  Ampliación de P55 solicitada por el usuario: organizar los elementos de la
  pizarra para seguir mejor las conexiones. El botón **Reorganizar** usa ahora
  un algoritmo por componentes y niveles, con ocho pasadas de ordenación
  baricéntrica de vecinos para reducir cruces entre niveles. Respeta dimensiones
  reales, separa componentes, maneja ramificaciones/ciclos y no modifica cables,
  puertos, ubicación física ni inventario. Las posiciones manuales existentes
  permanecen al refrescar; Reorganizar las sustituye explícitamente y guarda
  solo preferencias visuales, manteniendo grupos CPD/rack y navegación.
  **Verificación:** algoritmo puro con tarjetas de distintos tamaños, grafo
  cíclico, desconectados, orden de entrada invertido y 1.000 nodos; sin tarjetas
  solapadas, datos de entrada intactos y ramas ordenadas. Recorrido Chromium
  real con router/switch/tres equipos, preservación manual y reorganización
  explícita; archivo IDF intacto y captura inspeccionada. Dos pruebas correctas.
  Es una heurística reproducible, no garantiza el óptimo global de cruces.
  Pendiente Qt/instalables y evaluación visual en topologías reales grandes.

## Accesorios sin conexiones visibles solo en LANRACK — 12/11/2026

- [ ] **P136 · Media · Aplicado en vistas GUI; CLI/TUI, validación nativa y entrega pendientes.** Por indicación expresa
  del usuario, los elementos sin conexiones **bandeja, peine, organizador y
  panel de ventilación** deben representarse únicamente en **LANRACK**, por
  su función estética y de organización física. No deben aparecer como
  elementos en otros launchers, incluidos listados, diagramas, búsquedas y
  selectores de creación/asignación que los expongan como dispositivos.
  **Criterios de aceptación:** aplicar una clasificación explícita por tipo,
  no por nombre del elemento ni por estar temporalmente desconectado; un
  router o switch sin enlaces no se convierte en accesorio. Mantener su alta,
  edición, representación y gestión en LANRACK, conservando IDF, ubicación,
  ocupación de U y persistencia del proyecto. Las bandejas deben conservar
  sus dispositivos alojados y sus relaciones; esos dispositivos siguen
  visibles en los launchers donde corresponda, sin exponer la bandeja como
  dispositivo conectable ni inventar puertos. Filtrar presentación sin borrar
  registros ni romper referencias compartidas. Coordinar P78/P130/P133/P135;
  esta regla sustituye para estos tipos la exposición en LANWIRE prevista
  anteriormente en P135. No extender automáticamente a otros tipos no citados.
  **Ampliación expresa — 12/11/2026:** incorporar también los **SAI sin IP**
  y las regletas **PowerDistributionUnit (PDU)** a la representación exclusiva
  de LANRACK. Los **switches no gestionables sin IP** deben aparecer en
  **LANRACK y LANWIRE**, conservando puertos y enlaces físicos, pero no como
  equipos en LANIP. No inferir que un switch es no gestionable solo porque
  falta su IP: distinguir esa condición de un equipo gestionable pendiente
  de configurar o descubrir. Definir y validar los metadatos de clasificación
  y reevaluar la visibilidad cuando cambien IP o capacidad de gestión, sin
  eliminar registros ni conexiones. Un SAI con IP no queda excluido por esta
  regla; revisar su representación lógica según capacidades y servicios.
  **Criterio de organización:** LANRACK y LANWIRE priorizan la representación
  física (enfoque L1); LANIP representa el inventario lógico de red, combinando
  información L2/L3. Es una separación de vistas del mismo inventario, no una
  restricción que elimine datos MAC, puertos o relaciones útiles de otras capas.
  Validar matriz por tipo/IP/gestión, persistencia y ausencia de duplicados;
  conservar dispositivos lógicos alojados en bandejas y enlaces a través de
  switches no gestionables aunque sus vistas difieran entre launchers.
  **Implementación 12/11:** política compartida por tipo para las vistas GUI:
  LANWIRE filtra accesorios/PDU/SAI sin IP; LANIP, LANACCESS y LANMON contrastan
  registros lógicos con inventario físico por IDF. La IP lógica también cuenta
  para SAI y switches. Clasificación management opcional y versionada, con
  selector Gestionable/No gestionable/Sin especificar; ausencia de dato nunca
  implica no gestionable. LANRACK mantiene el inventario completo. LANWIRE
  excluye los tipos reservados de su catálogo de alta; los equipos alojados
  siguen visibles y editables, con colocación gestionada desde LANRACK.
  No se filtran cargas de almacenamiento usadas por mutaciones ni se borran
  credenciales, relaciones, puertos o historial. Pruebas GUI/API con archivos
  intactos, enlace físico conservado y cambios de IP/gestión; detalle en
  BACKLOG-VERIFICATION. Falta aplicar la política a CLI/TUI y certificar Qt,
  matriz completa y distribución; P136 no se declara cerrada.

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

- [ ] **P134 · Media · Correcciones visuales parciales en fuentes; validación nativa pendiente.** El
  usuario informa de que la imagen del switch asignado al rack no se ve bien
  y solicita revisar las skins de los elementos **rackmount**. Reproducir con
  el perfil y dimensiones del switch afectado antes de atribuir una causa:
  revisar escala, proporciones, altura en U, ancho de montaje y distribución
  de puertos, etiquetas y controles, tanto en el frente como en sus previews.
  **Caso adicional comunicado — 11/11/2026:** un **PATCHPANEL** se representa
  con la imagen de un **switch de 24 puertos**. Revisar la correspondencia entre
  tipo físico, perfil y skin automática o guardada, incluidos valores heredados
  y fallbacks. No asumir que compartir número de puertos implica compartir tipo
  de frontal. Añadir una regresión que distinga patch panel y switch de 24
  puertos, conservando sus datos y conexiones; causa aún sin reproducir.
  **Criterio de cierre:** representación legible y proporcionada, sin recortes,
  deformación, solapamientos ni puertos fuera del frontal; correspondencia con
  el perfil real de RJ45/SFP, sin inventar conexiones ni alterar el inventario.
  Comprobar perfiles pequeños y densos, elementos de varias U, tamaños de
  ventana, escala de fuente y temas. Ampliar la revisión a otras skins rackmount
  conservando sus diferencias de tipo; registrar capturas antes/después y
  regresiones del fallo reproducido. Relacionar con P66/P130 y revisión visual
  transversal; coordinar el caso específico de tomas PDU con P132.
  **Revisión y corrección 12/11:** se reproduce una similitud real: patch panel
  y switch compartían dibujo de puertos e indicador de alimentación. El panel
  ahora usa módulos pasivos numerados y sin indicador; switch mantiene su
  frente activo. La distribución de 48 SFP se separa del área de rótulos y los
  previews respetan el nombre guardado del elemento. Prueba Chromium y hoja
  comparativa inspeccionada a 1440/980 px; 51 regresiones correctas, seis omitidas.
  No se ha reproducido el caso concreto del proyecto del usuario ni se alteran
  skins explícitas guardadas por él. Faltan matriz visual completa, Qt y entrega.
  **Variantes RJ45+SFP — 12/11:** tras aceptación visual del usuario, revisada
  la distribución mixta: reserva proporcional para SFP y separación del bloque
  RJ45, manteniendo rótulos libres y puertos dentro del frontal. Prueba real de
  navegador sobre 17 combinaciones (5/8/16/24/48 RJ45 con 2/4/6 SFP, más 48+8
  y 50+2); conteos y geometría correctos. Comparativa visual ampliada e
  inspeccionada a 1440 px, generada también a 980 px. Qt/entrega pendientes.
  **Corrección de escala — 12/11:** el usuario informa de que el armario se
  reduce demasiado y no permite distinguir los frentes. La vista con skins
  deja de intentar encajar todas las U en la altura disponible: calcula su
  escala por ancho, con mínimo legible de 52 px/U, y usa scroll vertical para
  racks altos. Mantiene escala uniforme de los SVG y ajuste al ancho de ventana.
  Dos pruebas Chromium correctas, incluida un rack de 52 U a distintas alturas
  y anchuras; captura inspeccionada. No cambia inventario ni ocupación.
  **Bandeja oscura y equipos alojados — 12/11:** interior de bandeja oscuro
  como el fondo, sin rejilla de ventilación; miniaturas de router, OTG y switch
  pequeño dentro de ella, con nombre, IDF y conectores derivados del inventario.
  Se conserva el reborde de la bandeja y la ocupación de U del contenedor;
  no se crean montajes adicionales para los alojados. Los nombres completos
  están en el tooltip; si no caben todas las miniaturas, se indica el número
  restante. Captura de bandeja de 2 U con tres equipos inspeccionada; tres
  pruebas de revisión visual correctas. Relacionado con P78/P130/P133.

## Dispositivos pequeños ausentes al alojarlos en bandejas — 11/11/2026

- [ ] **P133 · Alta · Flujo corregido en fuentes; contraste del caso real y entrega pendientes.** El usuario
  informa de que, al añadir elementos dentro de una bandeja de LANRACK,
  no aparecen dispositivos pequeños como **routers y OTG**. Revisar también
  switches pequeños de sobremesa. Relacionado con P78/P130; añadir el acceso
  a Alojar dispositivo no acredita que su selector funcione en el caso real.
  **Investigación:** reproducir con el inventario y versión afectados, revisar
  datos recibidos, clasificación de montaje, filtros y ubicación vigente.
  Distinguir elementos existentes de tipos disponibles para crear; conservar
  evidencia si el elemento aún no existe en el inventario. Comprobar que el
  filtro que excluye dispositivos no rackmount del montaje directo en U no
  los excluya también, por error, del alojamiento en bandeja.
  **Criterio de cierre:** dispositivos compatibles del proyecto aparecen y
  pueden alojarse conservando identidad, puertos y conexiones; la bandeja
  reserva las U y sus alojados no consumen otras como montajes directos.
  Verificar elementos independientes y traslados desde otra ubicación con
  confirmación, cancelación sin cambios, guardado/reapertura y estados vacíos
  o errores traducidos. Prueba del recorrido GUI y regresión del origen real;
  no declarar resuelto solo por las pruebas anteriores con inventario sintético.
  **Avance 12/11:** reproducido el selector vacío cuando no hay equipos
  compatibles ya creados: faltaba explicación y acceso al alta desde ese
  formulario. Ahora distingue existentes de tipos nuevos, explica el estado
  vacío y ofrece Crear elemento dentro de la bandeja, reutilizando el alta
  de router/OTG/switch de sobremesa. Trasladar desde otra ubicación pide
  confirmación y conserva contexto/revisión del formulario. Se verifica alta
  desde inventario vacío, selección posterior, traslado cancelado/confirmado
  y guardado/reapertura VLF. Tres recorridos Chromium correctos y 85 pruebas
  relacionadas correctas (dos omitidas); nueva comprobación de persistencia
  correcta. No se atribuye aún el caso real del usuario a filtros ni se
  certifica su instalable: Qt, datos/versión afectados y entrega pendientes.

## Tomas eléctricas y apariencia de PDU — 10/11/2026

- [ ] **P132 · Media · Implementado en fuentes; validación nativa/entrega pendiente.** Rediseñar la
  representación de **PowerDistributionUnit (PDU)** en el rack virtual: sustituir
  el frente poco representativo por tomas eléctricas reconocibles, siguiendo
  las capturas y dibujos aportados por el usuario.
  **Creación:** permitir seleccionar el tipo de toma **Schuko** o **IEC** y
  conservarlo en el elemento; permitir revisarlo/cambiarlo al editar. Schuko
  debe representarse con pequeños receptáculos circulares, dos orificios y
  contactos de tierra; IEC con contorno rectangular de dos esquinas biseladas
  a 45 grados y sus contactos interiores, conforme al dibujo aportado.
  Precisar la variante IEC representada antes de implementar para que nombre
  y dibujo correspondan al mismo conector, sin asumir que todos los IEC son iguales.
  **Criterios de aceptación:** tomas distribuidas de forma legible en el frente,
  sin tapar nombre/ID ni desbordar la altura en U; apariencia coherente con el
  tema y la escala. Guardar/reabrir conserva el tipo y actualiza el frente en
  las vistas que lo representen. Definir compatibilidad para PDU existentes
  sin este dato, sin reinterpretarlo silenciosamente ni perder información.
  Reutilizar las skins vectoriales y el modelo físico, sin alterar conexiones
  existentes; etiquetas bilingües coherentes con P100 y catálogo de creación P130.
  **Implementación 12/11:** alta y edición permiten Schuko o IEC C13 y 1–24
  tomas; metadatos opcionales powerOutlets con schemaVersion=1, validados en
  el servicio y al leer la base IDF. Frente con receptáculos circulares/tierra
  o rectangulares biselados/contactos, sin convertir tomas en puertos de red.
  PDU antiguas sin dato siguen sin modificar y muestran Sin especificar;
  editar otros campos no les asigna un tipo implícitamente. El rótulo del
  frontal identifica PDU aunque conserve el perfil histórico blank.
  **Verificación:** 2 pruebas específicas (una con Chromium y reapertura VLF),
  94 regresiones correctas, seis omitidas y cinco subtests correctos. Captura
  inspeccionada y corregido rótulo heredado; Qt/instalables pendientes.

Evidencia nueva: P118 **102 pruebas correctas y una omitida**, superando sus dos
fallos anteriores bajo presión de recursos. Puente Qt básico y contexto P90/P88
correctos por launcher y en conjunto. Cierre P90: 13 recorridos Qt y 97 pruebas
correctas (dos omitidas). El 07/11 se comprueba el puente de escaneo con proyecto
y su recuperación ante fallo con/sin proyecto; también guardar/descartar/cancelar
LANIP con LANMON abierto y receptivo sobre el mismo VLF. Escaneo físico, varios propietarios entre procesos
y distribución pendientes. Servicios provisionales y navegación TUI: **22 pruebas
correctas** en selección conjunta; no prueba el instalable P122 del usuario.
Detalle y límites en `BACKLOG-VERIFICATION.md`, revisión del 05/11.

## Revisión de controles de edición por launcher — 10/11/2026

- [ ] **P131 · Media · Pendiente de revisión funcional y visual.** Revisar una
  selección representativa de controles de edición en las GUI de los seis
  launchers, tomando como inventario inicial
  [GUI-EDITING-COVERAGE-REVIEW.md](GUI-EDITING-COVERAGE-REVIEW.md). Distinguir
  controles ausentes, poco accesibles, duplicados y campos de solo lectura;
  no convertir todo dato técnico en un campo editable ni exigir la misma
  edición en aplicaciones con responsabilidades distintas.
  - **LANCTL:** crear/editar metadatos de proyecto, guardar/cancelar ajustes y
    disponibilidad de acciones sobre el proyecto seleccionado. Coordinar la
    eliminación con P125, sin autorizar borrados durante la revisión.
  - **LANIP:** nombre, alias, descripción, IP, IDF, icono y confirmación;
    creación y pertenencia a grupos. Revisar los controles que faltan para
    renombrar/eliminar grupos y editar su descripción; conservar BASIC y
    relacionar la reproducción del fallo de asignación con P127.
  - **LANWIRE:** Ver detalles/Editar (P129), nombre/alias/descripción, ubicación,
    rack/unidad/altura, puertos, PoE, medio y extremos de cable; guardar ficha,
    cancelar y guardar proyecto (P128).
  - **LANRACK:** ficha del ocupante, dimensiones del rack, frentes, mover/asignar,
    alta desde una unidad y bandejas multi-U. P130 ya está implementada en
    fuentes: revisar su disponibilidad, teclado y validación nativa pendiente,
    sin rehacer el menú. Verificar que editar afecta al elemento seleccionado.
  - **LANACCESS:** usuario, cambio de contraseña con confirmación, bloqueo,
    cancelación y errores; mantener ocultos los secretos actuales y respetar
    los identificadores/campos que el contrato declara de solo lectura.
  - **LANMON:** edición básica de equipo y grupos, acciones de monitor e
    incidencias. Determinar si se requiere un editor gráfico de perfiles y
    asignaciones avanzadas; registrar esa decisión antes de ampliar alcance.
  **Criterios de aceptación:** matriz de controles y recorridos con resultado
  comprobado/pendiente/no aplica, acceso por ratón y teclado, español/inglés,
  temas y tamaños admitidos. Diferenciar Guardar ficha de Guardar proyecto;
  verificar cancelación, errores recuperables, contexto obsoleto, estado sin
  proyecto y persistencia al reabrir. Documentar por separado fuentes,
  navegador, GUI nativa e instalables. Consolidar hallazgos con P94/P100,
  P98/P99 y P125–P130 sin cerrar tareas por mera presencia del control.

## Revisión de cobertura de edición GUI — 10/11/2026

Informe en [GUI-EDITING-COVERAGE-REVIEW.md](GUI-EDITING-COVERAGE-REVIEW.md):
matriz de los seis launchers, campos editables, límites de solo lectura y
comparación de servicios/controles. No cierra tareas existentes. Prioriza P130,
P129 y P125; identifica gestión gráfica incompleta de grupos en LANIP y deja
para decisión la paridad de perfiles/asignaciones avanzadas de LANMON.
Las diferencias de inventario lógico/físico y preferencias visuales/proyecto
requieren conservar contratos; no basta con mostrar todos los campos como JSON.

## Menú contextual por unidad del rack virtual — 10/11/2026

- [ ] **P130 · Media · Implementado en fuentes; validación nativa/entrega pendiente.** En LANRACK,
  abrir un menú contextual al hacer clic derecho sobre una unidad del rack
  virtual, con acciones vinculadas a esa unidad y al elemento que la ocupa,
  no al propio rack.
  - **Unidad ocupada:** ofrecer Ver detalles y **Editar** el elemento alojado.
    Si ocupa varias unidades, resolver el mismo elemento desde cualquiera de
    ellas y conservar su identidad y ubicación al editar otros datos.
  - **Unidad vacía:** sustituir Editar por **Crear elemento**, abriendo el alta
    con rack y unidad de destino preseleccionados. No crear otro rack.
  - **Asignar elemento existente:** ofrecer **Asignar** para seleccionar un
    elemento del mismo proyecto que esté sin ubicar o situado en otra ubicación.
    Mostrar su ubicación actual; si supone un traslado, explicar origen y destino
    y confirmar el movimiento, sin duplicar el elemento ni perder sus relaciones.
    Presentar la acción en unidades vacías; en unidades ocupadas, mantenerla
    deshabilitada con explicación salvo que exista un flujo explícito de sustitución.
  **Criterios de aceptación:** validar tipo de elemento, altura en U, límites
  del rack y espacio disponible en todo el tramo; impedir solapamientos y no
  desplazar al ocupante implícitamente. Crear/asignar/trasladar debe ser atómico;
  cancelar o fallar conserva origen y destino. Actualizar el rack y las vistas
  relacionadas y verificar persistencia al guardar/reabrir el proyecto (P128).
  Reutilizar servicios de edición y ubicación existentes, respetar permisos,
  contexto de proyecto, idiomas y acceso al menú mediante teclado.
  **Implementación 10/11:** menú por clic derecho y tecla Menú/Shift+F10 en
  unidades de las vistas simple y con frentes. Consulta de solo lectura y edición
  del ocupante; creación con rack/U fijados; asignación por ID existente con
  ubicación visible y confirmación del traslado. Asignar se deshabilita si la
  unidad está ocupada. Reutiliza rack_element y las validaciones transaccionales
  de ubicación; las altas desde una U no permiten crear racks ni cables.
  **Verificación:** dos recorridos Chromium reales (ambas vistas), edición,
  creación, asignación, traslado cancelado/confirmado y rechazo por altura;
  42 pruebas relacionadas correctas, una omitida. Detalle y límites en
  BACKLOG-VERIFICATION; queda pendiente Qt/instalables y entrega.
  **Aclaración del usuario y comprobación 10/11:** el alta debe reservar todas
  las U indicadas, también en bandejas de varias unidades. P78 ya incorpora las
  bandejas en fuentes; no es una función aún sin implementar. El formulario
  exige altura entera positiva (1–52 U) y el servicio valida el tramo completo.
  Dos recorridos de navegador comprueban bandeja de 2 U ocupando U10–U11 en
  ambas vistas y rechazo de otra bandeja de 2 U que colisionaría con U9 aunque
  empiece en U8 vacía. Conservar esta garantía para todos los tipos montables.
  **Ajuste visual 10/11:** acciones en menú flotante junto al cursor, en lugar
  del diálogo centrado; por teclado se ancla a la unidad enfocada. Se ajusta
  al viewport y al tema, con cierre exterior/Escape y navegación por flechas.
  Dos regresiones Chromium correctas e inspección de captura; Qt/entrega pendiente.
  **Bandejas y dispositivos pequeños 10/11:** el menú contextual de una bandeja
  ofrece ahora **Alojar dispositivo**, reutilizando el formulario existente de
  P78. Se comprueba alojar router, OTG y switch de cinco puertos en una bandeja
  de 2 U sin reservar otras U como montajes directos. Las bandejas existentes
  están incluidas en Asignar; crear una nueva corresponde a Crear elemento →
  Bandeja. Dos recorridos Chromium correctos en ambas vistas; entrega pendiente.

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

- [ ] **P128 · Alta · Corregida en fuentes y verificada en Chromium/Linux; certificación nativa pendiente.** El usuario
  informa de que no hay botón **Guardar** en el launcher LANRACK y amplía el
  mismo informe a **LANWIRE**, donde tampoco lo encuentra. Comprobar ambos
  launchers y su posible control compartido, sin dar por confirmada una causa común.
  Comprobar
  la interfaz y distribución afectadas para distinguir ausencia del control,
  ocultación por diseño adaptable o estado incorrecto de disponibilidad.
  **Resultado esperado:** acción Guardar visible y accesible por teclado,
  coherente con los demás launchers y vinculada al proyecto de trabajo vigente.
  Verificar que guarda los cambios de LANRACK y que estos se conservan al
  reabrir el proyecto; no limitar la corrección a mostrar un botón sin operación.
  Revisar también el comportamiento sin proyecto, coordinándolo con P98/P99,
  y presentar errores recuperables con su origen y textos de idioma.
  Conservar permisos, cambios pendientes y guardas frente a cambios de proyecto.
  **Avance 10/11/2026:** reproducida ocultación explícita compartida en
  `gui/launcher.js`; Guardar proyecto se muestra en ambos launchers y queda
  deshabilitado sin proyecto, con explicación traducida. Se conserva el RPC
  con contexto vigente; se evita repetir el guardado mientras está en curso.
  Verificados teclado, español/inglés, cambios de dimensiones de LANRACK,
  persistencia al reabrir, error recuperable y rechazo de contexto obsoleto.
  Evidencia en `BACKLOG-VERIFICATION.md`; pendiente recorrido Qt e instalables
  Windows/Linux. No se añade Guardar como al entorno provisional (P98/P99).

## Fallo al asignar grupos a elementos en LANIP/GUI — 09/11/2026

- [ ] **P127 · Alta · Corregido caso sin MAC en fuentes; validación nativa/entrega pendientes.** El usuario
  informa de que falla la asignación de grupos a los elementos en LANIP/GUI.
  Todavía no se dispone de mensaje de error ni de pasos que permitan distinguir
  un fallo del selector, envío RPC, validación, persistencia o actualización de
  la vista; no atribuir una causa sin reproducirlo.
  **Investigación y criterio de cierre:** recorrer la asignación y el cambio
  de grupo desde la interfaz, comprobar el grupo mostrado y el almacenado,
  recargar y reabrir el proyecto para verificar persistencia. Revisar selección
  del elemento, catálogo de grupos y contexto del proyecto; conservar permisos
  y validaciones. Comprobar cancelación y errores sin modificar otros elementos,
  grupos o proyectos. Corregir el origen reproducido, conservar su diagnóstico
  y añadir una regresión del recorrido afectado. Relacionar con P90/P88/P103
  si la reproducción identifica un problema del puente o del contexto.
  **Corrección 12/11:** localizado rechazo explícito de grupos sin MAC en
  el servicio y checkbox deshabilitado en GUI; Crear y añadir tampoco asignaba
  el grupo a esos elementos. Ahora usa deviceId estable mediante membresía
  opcional versionada, manteniendo members por MAC para grupos existentes.
  CLI y VLF conservan/representan ambos tipos; reapertura distingue los IDs
  mediante tabla opcional group_member_ids_v1. Dos pruebas específicas correctas
  (navegador incluido), 46 regresiones correctas y una omitida. Datos temporales,
  sin cambiar IDs ni proyectos del usuario. Alcance comprobado: elementos
  manuales sin MAC; otros posibles fallos y Qt/instalables siguen pendientes.

## Ajustar el ancho de columnas en listas configurables — 09/11/2026

- [ ] **P126 · Media · Pendiente de implementación.** Permitir ajustar el
  ancho de las columnas en todas las listas que tengan columnas configurables,
  de forma coherente entre los launchers. Inventariar las listas afectadas y
  reutilizar el comportamiento compartido en GUI y web donde corresponda.
  **Criterios de aceptación:** ajustar columnas individualmente desde su
  cabecera, con una alternativa accesible por teclado; conservar el ancho
  elegido por lista y columna al recargar o reabrir; permitir restablecer los
  anchos predeterminados. Mantener las preferencias al ocultar/mostrar columnas,
  sin interferir con selección, ordenación o filtros. Aplicar límites razonables
  y desplazamiento horizontal cuando sea necesario, conservando la alineación
  entre cabeceras y filas. Respetar idioma, escala de fuente y tamaño de ventana;
  no guardar esta preferencia visual en los datos del proyecto.

## Eliminar proyectos desde el gestor de LANCTL/GUI — 09/11/2026

- [ ] **P125 · Media · Pendiente de implementación.** El usuario informa de
  que el gestor de proyectos de LANCTL/GUI no ofrece una opción para eliminar
  proyectos. Añadir esa acción para el proyecto seleccionado, con confirmación
  explícita que identifique nombre y ruta y explique qué se eliminará.
  **Criterios de aceptación:** acción accesible desde el gestor; cancelar no
  modifica archivos; eliminar actualiza la lista y presenta errores recuperables
  conservando su origen. Comprobar proyectos abiertos o usados por otros
  launchers y cambios sin guardar antes de permitir la eliminación. Definir y
  mostrar el tratamiento del VLF y su workspace asociado, evitando borrar
  datos compartidos, credenciales o archivos de otros proyectos. Respetar
  permisos, guardas de contexto y recursos de idioma. Esta entrada registra
  la funcionalidad pendiente; no autoriza eliminar ningún proyecto ahora.

## Navegación común de la web LAN — 08/11/2026

- [ ] **P124 · Alta · Implementado en fuentes y desplegado en RPi5; validación de distribución pendiente.**
  Reutilizar las páginas HTML/CSS/JS de las GUI existentes dentro de una web
  común, con barra lateral plegable para LANCTL, LANIP, LANWIRE, LANACCESS,
  LANRACK y LANMON. Rutas `/lanctl/panel`, `/lanctl/ip`, `/lanctl/wire`,
  `/lanctl/access`, `/lanctl/rack` y `/lanctl/mon`; `/lanctl` abre el panel.
  Conservar proyecto compartido y preferencias de idioma y tema del servicio
  (verde grafito por defecto). El puente HTTP adapta las API GUI existentes,
  con lista explícita de métodos, RBAC, CSRF y guardas de contexto de proyecto;
  la bóveda de LANACCESS se aísla por sesión autenticada.
  **Verificación:** 63 pruebas correctas, 7 omitidas y 20 deseleccionadas en
  Linux; recorridos del navegador contra la RPi5 registrados en
  `BACKLOG-VERIFICATION.md`. Se mantienen las rutas HTTP anteriores.
  **Pendiente:** pruebas de distribución y revisión funcional exhaustiva de
  todas las operaciones de cada módulo. La configuración del proxy inverso
  se realiza desde otro ordenador y se mantiene independiente de este cambio.
  Las acciones exclusivas del escritorio no ejecutan terminales del servidor.
  **Ampliación del menú:** distribución sin scroll, plegado completo,
  Configuración general debajo de los launchers y bloque inferior Hardware,
  DNS y WireGuard VPN mediante enlaces del despliegue. El proxy Caddy fue
  localizado ya configurado por el trabajo externo; no se modificó aquí.

## Columna IDF opcional en LANIP GUI — 05/11/2026

- [ ] **P123 · Media · Implementado y comprobado en fuentes; entrega pendiente.** Añadir **IDF** a la lista
  de opciones del selector **Columnas** de LANIP/GUI, para permitir visualizar
  el identificador de cada elemento en el inventario. Debe estar **deseleccionado
  por defecto** y mostrarse únicamente cuando el usuario active esa columna.
  **Criterios de aceptación:** IDF aparece entre las columnas disponibles;
  inicialmente está desmarcado y oculto en la tabla; al activarlo se muestra
  el IDF correspondiente a cada elemento y al desactivarlo vuelve a ocultarse.
  Respetar las preferencias de columnas existentes y los recursos de idioma.
  **Implementación 07/11:** payload GUI con `idf` conservando `id`; cabecera y
  celdas IDF, ocultas inicialmente. Las preferencias antiguas sin clave `idf`
  reciben `false`; una elección explícita se conserva al recargar. La vista
  Completa permite mostrarla junto a todas las demás columnas.
  **Verificación:** 17 pruebas de backend y una prueba Chromium real correctas
  (inicio, preferencias antiguas, activar/desactivar y recarga). Detalle en
  `BACKLOG-VERIFICATION.md`. Pendiente distribuir el cambio en instalables.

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

1. **P90 y contexto P88/P103:** completar la matriz pendiente del puente GUI y
   del proyecto real; P103 se usa como contexto, sin reabrir su corrección.
   Comprobar también P122 en el instalable afectado; la corrección POSIX está
   probada en fuentes, pero el artefacto del usuario sigue sin verificarse.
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

  **Contrato:** `info.json` debe declarar versión del formato del paquete,
  código del idioma, nombres visible/nativo, versión de la traducción, autor,
  compatibilidad con LANCTL e inventario de archivos. Identificar el idioma
  por sus metadatos (`es`, `en`, etc.), no por el nombre del archivo. Definir
  el esquema de cada JSON y conservar secciones CLI/TUI/GUI cuando procedan.
  Mantener las claves públicas existentes al mover textos entre módulos;
  distinguir versión del contenedor, esquema del catálogo y versión del programa.

  **Carga y almacenamiento:** leer los miembros del ZIP sin extracción
  permanente y cargar los recursos compartidos y del launcher necesario.
  Mantener un único paquete por idioma para instalar, exportar y actualizar.
  Separar los paquetes oficiales de solo lectura de idiomas/personalizaciones
  del usuario. Documentar precedencias entre personalización, catálogo oficial,
  idioma base e inglés de respaldo, y el aviso mínimo si no se pueden cargar
  recursos. No confundir idioma predeterminado, seleccionado y de respaldo.

  **Revisión del empaquetado:** coordinar con el análisis de
  `LANGUAGE-STORAGE-REVIEW.md` la reducción de catálogos completos repetidos en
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

  **Migración e integración:** crear una versión nueva del contrato de paquete y
  detectar los `.lang` JSON v1/v2 existentes para conservar su lectura o permitir
  conversión explícita, sin pérdida ni sobrescritura silenciosa. Actualizar gestor,
  comandos `language`, generadores, manifiestos/hashes, auditorías, exportación,
  recursos GUI e instaladores Windows/Linux/terminal. Revisar las extensiones
  `language` de plugins sin romper permisos ni catálogos publicados. Coordinar con
  P100, P105/P106, P117 y P120; mantener extensible el listado de idiomas.

  **Criterio de cierre:** instalar, listar, seleccionar, validar y exportar
  paquetes inglés/español; comprobar cada launcher y CLI/TUI/GUI, textos comunes,
  carga selectiva, fallback y conservación de claves. Verificar archivos antiguos,
  traducciones personalizadas, paquetes parciales o inválidos, duplicados,
  compatibilidad, cancelación y fallos de actualización. Probar usuario/servicio,
  instalados/portables, ausencia de red y builds reales Windows/Linux. Aplicar
  `DEVELOPMENT-CHECKLIST.md` y documentar el formato y las herramientas de autoría.
  **Indicación:** solo registrar; implementación pendiente.

## Opciones seleccionables en el instalador de terminal — 04/11/2026

- [ ] **P120 · Media · Pendiente de diseño e implementación.** Ampliar el
  instalador de terminal con un asistente interactivo que permita seleccionar
  opciones equivalentes a las del instalador gráfico, aunque la primera entrega
  no incluya todas. Ofrecer menús, casillas y campos manejables con el teclado,
  navegación entre pasos y un resumen con confirmación antes de instalar.

  **Opciones previstas:** idioma del asistente y del programa, componentes,
  plugins y herramientas de red, instalación opcional de GUI, servicio LANMON,
  completado de terminal y accesos directos compatibles con el equipo. Contemplar
  configuración de la primera cuenta remota y apertura posterior o preparación
  del primer escaneo cuando correspondan. El tema puede elegirse por nombre o
  con una muestra textual, sin exigir la previsualización del asistente gráfico.
  Definir y documentar qué opciones se incluyen en cada entrega; no mostrar como
  funcionales controles que todavía no apliquen una opción real.

  **Integración:** revisar `install.sh` y los demás puntos de instalación por
  terminal afectados. Compartir validaciones y lógica de instalación con el
  asistente gráfico, conservando argumentos y modos no interactivos existentes.
  Funcionar sin escritorio y en sesiones SSH; detectar terminal interactiva y
  ofrecer una alternativa textual si no se dispone de la biblioteca TUI elegida.
  Instalar o explicar los requisitos necesarios sin introducir dependencias GUI.
  No bloquear automatizaciones esperando respuestas cuando no hay terminal.

  **Comportamiento:** conservar preferencias al actualizar, aplicar realmente
  las selecciones y permitir cancelar o volver atrás antes de confirmar.
  Solicitar elevación solo para las operaciones necesarias y mantener los datos
  personales con su usuario. Ocultar contraseñas, restaurar la terminal al salir
  o fallar y mostrar errores recuperables con su origen. Mantener recursos de
  idioma separados del código y paridad inglés/español.

  **Coordinación y cierre:** coordinar con P105/P106 (idiomas), P117 (GUI
  opcional), P118 (accesos directos), P119 (preferencia de arranque) y P115
  (certificación). Verificar selección y aplicación de opciones, actualización,
  cancelación, errores, permisos, terminal pequeña, SSH y ausencia de escritorio;
  comprobar que los modos por argumentos y no interactivos siguen funcionando.
  Aplicar `DEVELOPMENT-CHECKLIST.md` y documentar diferencias por plataforma.
  **Indicación:** solo registrar; implementación pendiente.

## Preferencia de arranque sin argumentos en todos los launchers — 03/11/2026

- [ ] **P119 · Media · Arranque compartido implementado en fuentes; integración de distribución y validación nativa pendientes.**
  Unificar el arranque sin argumentos para que los seis ejecutables respeten
  la preferencia persistente `startup.interface` (`cli`, `tui` o `gui`;
  inicialmente `cli`). Es una ampliación del alcance original de P12, que
  contemplaba solamente LANCTL; no reabrirla como si hubiera exigido ya esta
  uniformidad. Conservar la prioridad de comandos e interfaces explícitos y
  la ejecución no interactiva de ayuda, versión y servicios.

  **Situación comprobada:** `core/session.py`, en `coordinated_launcher`,
  transforma la preferencia en `--cli`, `--tui` o `--gui` solo cuando
  `launcher == "lanctl"` y no hay argumentos. `startup.interface` se representa
  internamente como `startupInterface` y se configura mediante
  `lanctl settings --startup-interface cli|tui|gui`. Sin argumentos, LANIP,
  LANWIRE, LANRACK y LANACCESS abren sus TUI sin consultar esa preferencia;
  LANMON ejecuta `status` y termina. La documentación actual limita expresamente
  la preferencia a LANCTL: actualizarla al ampliar el contrato, incluidos los
  ejemplos y referencias CLI/web afectados. Revisar también el enrutamiento
  `lanctl LAUNCHER` sin opciones para que coincida con el ejecutable directo.

  **Coordinación:** corregir la clasificación de sesiones antes de crearlas.
  Actualmente LANWIRE, LANRACK y LANACCESS sin argumentos ejecutan TUI pero
  quedan registrados como CLI; el adaptador reconoce el TUI implícito solo
  de LANIP. El modo registrado, los eventos y las capacidades de control deben
  corresponder a la interfaz realmente abierta. Resolver la selección de modo
  en un punto compartido, considerando reentrada desde consolas y sesiones
  existentes sin duplicar sesiones ni aplicar la preferencia a comandos internos.

  **Ejecutable y accesos directos:** distinguir el ejecutable principal sin
  argumentos de un acceso con interfaz explícita. `LANCTL.exe` directamente
  respeta la preferencia; el host `lanctl-window.exe` añade `--gui`, incluso
  cuando no recibe argumentos. Los accesos Windows «LANCTL GUI», «LANCTL CLI»
  y «LANCTL TUI» fuerzan su modo; el acceso de escritorio actual fuerza TUI.
  Conservar los accesos identificados por modo y ofrecer un acceso genérico
  «LANCTL» que siga la preferencia, coordinado con P118 y los instaladores.
  Resolver terminal para CLI/TUI y apertura GUI sin consola innecesaria en
  Windows/Linux; no asumir que cambiar la configuración altera argumentos de
  accesos existentes. Documentar la diferencia en configuración y ayudas.

  **GUI opcional:** coordinar con P117 el caso de preferencia GUI guardada pero
  componente ausente. Definir una política comprensible y comprobable para el
  arranque implícito, preservando la preferencia del usuario; `--gui` explícito
  debe informar de la ausencia y de cómo instalar el componente. No confundir
  un error real de arranque gráfico con la ausencia esperada del componente.
  Mantener ámbitos de configuración, proyectos y permisos; textos y errores
  mediante los sistemas compartidos de idiomas y diagnóstico.

  **Evidencia de la revisión:** 70 pruebas y 360 subpruebas de
  `tests/test_backlog_startup.py` y `tests/test_interface_preferences.py`
  aprobadas. Las 18 combinaciones de preferencia/launcher se comprobaron en el
  adaptador con dependencias simuladas; esto no certifica ventanas reales ni
  doble clic en instalables. Las consecuencias completas del modo de sesión
  incorrecto quedaron pendientes de evaluación.

  **Criterio de cierre:** matriz de seis launchers × tres preferencias, tanto
  directos como enrutados, con configuración persistida y datos temporales;
  comprobar argumentos explícitos, comandos, ayuda/versión, servicios y reentrada.
  Validar el modo real y registrado, instancias GUI existentes, preferencia
  ausente/inválida y errores de lectura de configuración sin ocultarlos.
  Recorrer terminal, doble clic, accesos genéricos y por modo en instalaciones
  reales de Windows/Linux, con y sin GUI, tras actualización y en portable.
  No iniciar escaneos ni servicios por el mero arranque de una interfaz.
  **Indicación original:** solo registrar. Sustituida el 04/11/2026 por la
  solicitud del usuario de continuar con la siguiente tarea de la lista.
  **Avance del 04/11/2026:** el adaptador compartido aplica la preferencia a los
  seis launchers antes de crear su sesión; el modo registrado coincide con el
  argumento resuelto. Conserva comandos/modos explícitos, ayuda/versión y la
  reentrada del mismo launcher. Pruebas del adaptador cubren 126 casos, incluidos
  enrutamiento simulado, valores ausentes/inválidos y cierre de sesión; otras
  70 pruebas y 360 subpruebas existentes pasan. No certifican ventanas reales.
  Actualizadas ayudas bilingües y documentación. Pendientes: accesos genéricos,
  terminal/doble clic en instalables y política de GUI ausente coordinada con
  P117. La tarea permanece abierta; no se han generado instaladores.

## Creación de accesos directos desde LANCTL — 03/11/2026

- [ ] **P118 · Media · Servicio y adaptadores CLI/GUI implementados en fuentes; validación Windows y distribución pendientes.** Incorporar al
  programa una herramienta para crear accesos directos a arranques específicos
  de LANCTL y sus launchers, sin depender de volver a ejecutar el instalador.
  Permitir guardar el acceso en un directorio elegido por el usuario y proponer
  por defecto la carpeta del ejecutable de la distribución en uso.
  Ejemplo solicitado: un acceso «LANCTL TUI» cuyo destino sea `lanctl.exe`
  y cuyos argumentos sean `--tui`; prever igualmente CLI, GUI y otros launchers
  compatibles con los parsers reales de esa versión.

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
  terminal adecuado. CLI/TUI deben disponer de terminal interactiva y la GUI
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

  **Coordinación:** reutilizar servicios y adaptadores de plataforma existentes,
  iconos y mecanismos de arranque del instalador; mantener la lógica fuera de
  una única interfaz. Coordinar con P92/P116 para recursos gráficos, P117 para
  no ofrecer GUI cuando no esté instalada y P115 para certificación nativa.
  Aplicar `DEVELOPMENT-CHECKLIST.md`: textos en recursos de idioma,
  inglés/español, errores con origen y catálogo, documentación y pruebas.

  **Criterio de cierre:** crear y abrir accesos CLI/TUI/GUI en Windows y Linux;
  comprobar launchers y argumentos compatibles, icono y carpeta de trabajo,
  persistencia y proyecto sin cambios, permisos insuficientes, destinos elegidos,
  rutas especiales, cancelación, reemplazo y ejecutable ausente. Verificar
  instalación nueva, actualización, distribución sin GUI y traslado portable;
  documentar los límites de cada escritorio y comprobar que los accesos no
  requieren elevación para el uso normal ni dejan procesos o terminales indebidos.
  **Avance 04/11/2026:** el usuario autoriza continuar la siguiente tarea tras
  P119. Se implementa `core/shortcuts.py`: plan previo con ejecutable, modo,
  destino, directorio de trabajo e icono opcional, seis launchers y modos
  explícitos CLI/TUI/GUI; creación Linux atómica sin sobrescritura ni elevación,
  con limpieza de temporales y conservación de errores originales de E/S.
  No admite argumentos libres ni altera preferencias o proyectos. 38 pruebas
  pasan, incluida validación `desktop-file-validate` y apertura mediante Gio de
  un ejecutable temporal que registra argumentos y directorio de trabajo.
  Rutas con espacios, Unicode, comillas, `$` y acentos graves comprobadas.
  Se rechaza `%` en la ruta ejecutable: Gio no abre ese caso aunque el validador
  acepte el archivo. También se rechaza `=` conforme a Desktop Entry.

  **Segundo avance 04/11/2026:** comando Linux `lanctl shortcut` conectado al
  parser público, con vista previa JSON por defecto y escritura explícita con
  `--create`. Permite launcher, modo, nombre, destino, directorio de trabajo e
  icono. Ayudas/estados en inglés y español. Resuelve la carpeta de ejecutables
  compilados sin usar extracción/cwd; en fuentes exige `--distribution`. Detecta
  ausencia del módulo GUI. Diagnóstico con origen propio y excepción conservada;
  Clink y referencias regenerados. 55 pruebas y 6 subpruebas pasan.

  **Tercer avance 04/11/2026:** acción «Crear acceso directo» en LANCTL GUI
  con aplicación, modo, nombre, selectores de carpetas/icono, vista previa y
  confirmación local. La creación utiliza un token de vista previa de un solo
  uso, invalida borradores anteriores y mantiene el diagnóstico original junto
  al mensaje traducido. No exige proyecto. La cancelación del selector conserva
  el valor del campo; cancelar la confirmación no crea archivos. Formulario
  probado con DOM ligero sin navegador; revisión visual nativa pendiente.

  **Cuarto avance 04/11/2026:** adaptador Windows `.lnk` implementado en
  fuentes y conectado a CLI/GUI. Usa WScript.Shell mediante PowerShell del
  sistema, código fijo y datos JSON por stdin; destino, argumentos, carpeta e
  icono separados. GUI apunta a `lanctl-window.exe`; CLI/TUI a cada launcher
  con switch explícito. Valida nombres reservados de Windows y existencia de
  ejecutables/iconos. Guardado temporal, comprobación de propiedades antes de
  publicar y rename Windows sin sustitución. Sin elevación. 39 pruebas pasan
  en Linux (planificación y transporte simulados), 1 comprobación COM nativa
  omitida por plataforma. No equivale a una validación Windows.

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

  **Pendiente:** completar el inventario GUI real, validación Windows `.lnk`, iconos,
  reemplazo confirmado, reparación y recorridos nativos completos. El servicio
  está expuesto por CLI/GUI en fuentes, pero aún no integrado en los instaladores.
  P118 sigue abierta y no se certifica distribución por estas pruebas.

## Instalación opcional de la interfaz gráfica — 03/11/2026

- [ ] **P117 · Media · Pendiente de diseño e implementación.** Añadir a los
  instaladores Windows y Linux una casilla **«Instalar interfaz gráfica (GUI)»**,
  marcada por defecto en instalaciones nuevas. Al desmarcarla, instalar una
  base CLI/TUI funcional sin el componente gráfico de escritorio ni sus
  dependencias exclusivas. La selección debe controlar archivos reales, no
  limitarse a ocultar accesos directos o impedir abrir la GUI.

  **Empaquetado:** revisar `LANCTL.spec`, que incorpora módulos y recursos GUI
  en los launchers de consola; separar base y componente gráfico al compilar.
  En Inno Setup, asociar archivos, accesos y acciones al componente opcional.
  En Linux, evaluar paquetes base/GUI o variantes equivalentes y retirar las
  dependencias gráficas obligatorias del paquete base. Mantener una vía de
  instalación por terminal para equipos sin escritorio: el asistente Linux
  actual es gráfico y sus requisitos son independientes de la GUI instalada.
  Definir también el alcance de los paquetes portables y actualizar los
  scripts de distribución, metadatos y verificaciones de artefactos afectados.

  **Comportamiento:** conservar la elección al actualizar; permitir añadir
  posteriormente la GUI y retirarla de manera controlada al modificar la
  instalación. No eliminar proyectos, credenciales ni preferencias del usuario,
  ni bibliotecas compartidas con otros programas. Sin GUI, no crear accesos
  gráficos ni ejecutar apertura automática o asistentes que la requieran;
  revisar primer escaneo y configuración de acceso remoto y ofrecer recorridos
  CLI/TUI cuando correspondan. Resolver `--gui` sin el componente mediante un
  mensaje traducible que explique cómo instalarlo y un código de salida definido.
  Separar GUI de escritorio y acceso web remoto: conservar los recursos web
  necesarios para HTTPS sin imponer el runtime gráfico de escritorio.

  **Compatibilidad y prioridad:** mejora compatible prevista en el camino a
  1.0.0, después de los defectos de integridad y disponibilidad; no depende de
  la reestructuración general de 2.0. Coordinar con P105/P106 y los instaladores
  existentes. Mantener recursos de idioma separados del código, inglés/español,
  contratos públicos y referencias de opciones de instalación/silenciosas.

  **Criterio de cierre:** verificar instalaciones nuevas con la casilla marcada
  y desmarcada en Windows y Linux; CLI/TUI de los seis launchers, ausencia real
  de dependencias exclusivas de escritorio, manejo de `--gui`, accesos directos,
  finalización y acceso web remoto. Probar actualización desde instalaciones
  existentes, conservación de la elección, incorporación/retirada de GUI,
  desinstalación, modo silencioso y fallos recuperables. Registrar tamaños de
  instalación y dependencias antes/después sin prometer ahorros no medidos.
  **Indicación:** solo registrar; implementación pendiente.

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

Registro inicial solicitado desde el chat AUDITOR-INGENIERO como planificación.
Los avances posteriores se indican expresamente en cada entrada; el registro
inicial por sí solo no implica una corrección implementada. Evidencias
obtenidas sobre `experimental-gui`, commit `e48311f`, versión 0.3.4-alpha.2;
revalidar el comportamiento al implementar si las fuentes han cambiado.
Las prioridades P1/P2 siguientes expresan riesgo; P107–P115 identifican tareas
del backlog, no IDs públicos del Core.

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
  **Criterio de cierre:** validación equivalente desde CLI, TUI, GUI y contexto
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

- [ ] **P115 · Media (P2) · Validación pendiente. Completar comprobaciones de
  estabilidad y establecer medidas de rendimiento.** La auditoría fue por
  muestreo en Python 3.14.4: 27 pruebas de persistencia/coordinación y 57 de acceso
  pasaron; el bloque monitor/plugins tuvo el resultado descrito en P114.
  Pasaron Ruff sobre `src`, higiene, catálogo de errores, referencias CLI/web
  y `pip check`. No se ejecutaron suite completa, instaladores, Windows,
  mediciones de carga ni auditoría actualizada de vulnerabilidades de dependencias.
  **Validación dividida (04/11):** 162 archivos en procesos pytest separados,
  secuenciales y supervisados por memoria: 1.854 pruebas correctas, 96 omitidas,
  21 deseleccionadas y 1.008 subpruebas correctas, sin avisos. Se corrigió una
  dependencia de caché de importación en el test de iconos frío, sin cambiar
  producción. No equivale a una suite única con estado compartido; P114 y la
  certificación Windows/instalables/rendimiento siguen pendientes.
  **Última instantánea validada (04/11, 05:34 Madrid):** tras la mitigación
  de reserva virtual descrita en P114, pasada nueva completa de 162 archivos,
  con fuentes inmóviles: 1.864 pruebas y 1.008 subpruebas correctas, 96 omitidas,
  21 deseleccionadas y cero avisos. Node de P97 habilitado. Sigue siendo una
  validación por procesos separados, no una certificación de estado compartido.
  Completar esas comprobaciones sobre las versiones soportadas y medir escaneo,
  inventarios grandes y monitorización con cargas reproducibles: CPU, RAM,
  latencia, concurrencia y tiempo de cierre. Proponer optimizaciones adicionales
  solo a partir de cuellos de botella medidos.
  **Observación de revisión (05/11):** el smoke Qt conjunto termina con código
  0 y comprobaciones correctas, pero emite `Release of profile requested but
  WebEnginePage still not deleted. Expect troubles !`. Registrar y clasificar el
  ciclo de destrucción del arnés/Qt antes de certificar cierre; no se ha aislado
  una causa de producto ni se afirma cierre nativo completo. El aviso de actividad
  sin sesión GUI del mismo arnés se distingue del arranque normal: el smoke no
  registra sesiones. No se usa esta pasada para certificar entrega a LANMON.
  **Criterio de cierre:** registrar versiones, plataforma, carga y resultados;
  resolver o clasificar fallos y vulnerabilidades aplicables, cubrir instalación,
  actualización y recuperación en Windows/Linux. Al implementar P107–P113,
  preservar IDs públicos y contratos, actualizar referencias cuando corresponda
  y regenerar/comprobar `errorList.txt` si cambian puntos de error.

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

- [x] **P103 · Alta · Corregida y verificada en fuentes — 27/10/2026.** El usuario
  comunica que hay un proyecto seleccionado en LANCTL GUI, pero no aparece
  dentro de LANIP. Según su observación, los demás launchers parecen reflejar
  correctamente la selección; todavía no se ha verificado esa comparación.
  Registrar como caso específico de la sincronización global **P88**.

  **Alcance por determinar:** distinguir si falta únicamente el nombre/estado
  visual del proyecto o si LANIP también conserva datos/contexto de otro
  entorno. No se ha confirmado la causa ni una pérdida de datos. Comprobar
  LANIP abierto antes del cambio, apertura después de seleccionar proyecto,
  reapertura y cambios sucesivos entre dos proyectos; comparar el arranque
  desde LANCTL con la invocación directa de LANIP GUI.

  **Revisión inicial de fuentes:** LANIP dispone de `sync_project`, que devuelve
  conjuntamente proyectos e inventario. La GUI consulta esa actualización al
  recibir `desktopDataChanged`; aplaza el refresco mientras hay edición, modal
  abierto u operación en curso. Revisar la carga inicial, la entrega de eventos
  desde sesiones/LANCTL, la reanudación del refresco aplazado y la actualización
  coherente de nombre, contexto e inventario. Estos puntos son recorridos de
  investigación, no una causa reproducida.

  **Resultado esperado:** LANIP utiliza y muestra el proyecto elegido en LANCTL,
  tanto al abrirse como al cambiar de proyecto con ambas ventanas abiertas,
  sin mezclar datos ni descartar una edición. Mantener la selección centralizada
  en LANCTL conforme a P88 y las guardas contra operaciones de otro contexto.
  **Criterio de cierre:** reproducción nativa del caso, regresiones de arranque
  y sincronización, pruebas con/sin proyecto, dos VLF diferenciables, edición
  pendiente y escaneo en curso; nombre/contexto/inventario coherentes tras el
  refresco y comparación explícita con los demás launchers.

  **Resultado:** reproducida la falta de convergencia de la página real de
  LANIP al cambiar la selección desde LANCTL sin entregar la notificación
  `desktopDataChanged`. La carga inicial sí enlaza correctamente en la prueba;
  no se atribuye a esta causa toda posible incidencia de arranque. Antes, el
  refresco dependía exclusivamente de esa señal. Se añade `project_selection`,
  consulta de solo lectura de la identidad compartida; LANIP la comprueba
  como respaldo cada cinco segundos y refresca juntos nombre/contexto/inventario
  al detectar cambios. Recuperar el foco también solicita sincronización.
  Se evitan consultas solapadas y se aplaza tanto la comprobación como la
  aplicación de resultados con edición, modal u operación en curso; una
  respuesta que llega cuando la vista ya cambió se descarta y reintenta.
  Las guardas del contexto original siguen protegiendo escrituras obsoletas.
  Regresiones con dos VLF distintos, señal ausente, edición, formulario y
  escaneo simulado en `test_lanip_project_sync_browser.py`. Prueba nativa Qt
  con las seis páginas reales y cambios sucesivos sin proyecto → primer VLF
  → segundo VLF, además de inventarios diferenciables. No se han recompilado
  instalables; su certificación Windows/Linux sigue siendo posterior.

## Configuración GUI con pestañas — 27/10/2026

- **P94, integración verificada en LANCTL GUI:** el usuario aprueba el prototipo GUI como
  subventana de Settings. Integrado el diseño modal en el botón Configuración,
  con catálogo real, búsqueda, pestañas y controles tipados. Hay 68 controles
  distintos en el catálogo GUI actual (69 entradas, descontando el alias
  compuesto redundante de acceso remoto). No se eliminan preferencias visibles.
  Se incluyen ajustes del proyecto y engranajes de launchers; las demás
  interfaces de configuración de aplicaciones mantienen su seguimiento.
  Pruebas de cobertura del catálogo, guardado atómico del programa, validación,
  descarte, carpetas, proyecto obsoleto y adaptación de tamaños registradas en
  `BACKLOG-VERIFICATION.md`. Por petición expresa del usuario, el rediseño
  figura como tarea pendiente P94: la implementación local no equivale a su
  aceptación final ni al cierre del alcance transversal.
  **Encargo actual — 27/10/2026:** revisada y validada la integración de
  LANCTL/GUI con guardado real; completados foco inicial del buscador, navegación
  de pestañas por teclado, estado ocupado accesible, descripción del modal,
  búsqueda sin resultados y presentación legible de errores en temas claros
  y oscuros. Verificados los cinco temas integrados a 1100×850, 560×500 y
  390×650, con botones de cierre/guardado visibles y sin desbordamiento
  horizontal. El modal nativo Qt carga el catálogo real. El alcance de otras
  aplicaciones y la certificación de instalables conservan su seguimiento.

## Alta manual de elementos LANIP — 27/10/2026

- [ ] **P102 · Implementada en fuentes; validación de distribución pendiente.**
  La barra de búsqueda conserva su comportamiento y Enter busca; incorpora
  botones Buscar y Añadir elemento. El segundo abre un formulario con nombre,
  alias, IDF, IPv4, MAC y descripción, y acciones Cancelar/Añadir. El texto del
  buscador propone IP, MAC, IDF o nombre según su formato. Cancelar no escribe;
  los errores conservan abierto el formulario. Al crear, se limpia el filtro
  para mostrar el nuevo elemento. El envío conserva el contexto de proyecto
  mostrado al abrir el formulario y admite trabajo sin VLF.
  El alta manual tiene una operación específica del servicio, sin relajar
  `add_device` para clientes existentes: IDF normalizado único, alias y MAC
  conocidos únicos, IPv4 validada y MAC opcional. Puede reutilizarse una IP
  sin actividad reciente; se rechazan colisiones con equipos vistos en los
  últimos diez minutos o activos en la ventana actual. No supone un sondeo
  nuevo de la red al guardar. Cada alta obtiene identidad propia aunque no
  tenga MAC o comparta IP. El escaneo completa MAC conservando identidad y
  datos manuales cuando la coincidencia por IP es inequívoca; una dirección
  ambigua no autoriza fusionar identidades distintas.
  Las etiquetas nuevas están en los catálogos inglés/español; un catálogo
  inglés instalado antiguo recurre a las claves nuevas incorporadas sin
  sobrescribir sus traducciones. Se aplican guardado y auditoría existentes.
  Pruebas específicas de servicio y navegador en `tests/test_manual_device.py`
  y `tests/test_manual_device_browser.py`; comprobación visual del formulario
  y de la barra en Chromium, incluidos anchos de 1280, 760 y 390 píxeles.
  Validación: suite completa **1.618 pruebas y 1.008 subpruebas correctas**,
  83 omitidas y 21 deseleccionadas; **5 pruebas de navegador correctas** del
  bloque formulario/terminal/inventario. Puente Qt/pywebview offscreen con
  páginas reales de los seis launchers y alta LANIP sin MAC e IDF `AB-12`
  correcta, usando exclusivamente datos temporales. Ruff/formato, catálogo de
  errores, referencias CLI/web, higiene y diff correctos.
  Falta certificación en instalables Windows/Linux; no se ha reconstruido ni
  publicado el programa instalado.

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

- **P90:** causa reproducida y corregida en el puente Qt de Linux. El parámetro
  posicional `arguments` ocultaba el objeto JavaScript que pywebview serializa;
  ahora se llama `action_arguments`, conservando el alias Python por palabra
  clave y el contrato RPC posicional. Las páginas reales de los seis launchers
  pasan `project_state` por su adaptador JS y rechazan contexto obsoleto y
  métodos no autorizados. Falta completar la matriz de escaneo, guardado,
  reapertura y cierre con/sin cambios y la comprobación nativa en Windows;
  P90 no se cierra todavía en toda su extensión.
- **P96:** completada en fuentes. «Nuevo grupo» se encuentra en la barra inferior
  del inventario; sigue disponible sin equipo seleccionado, respeta operaciones
  en curso y modo remoto. Comprobados creación, teclado y tamaños 390–1280 px.
- **P101:** completada en fuentes. El scroll conserva la posición y selección;
  las consultas vacías no alteran el DOM. Se sigue la salida solo desde el final,
  con botón «Ir al final» y hasta 20.000 caracteres de historial. El recorte
  conserva el anclaje del contenido retenido; el contenido eliminado por el
  límite deja de estar disponible. Comprobaciones automatizadas de ratón,
  teclado, selección, recorte y reanudación del seguimiento en Chromium/Linux.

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

- [x] **P101 · Media · Corregida en fuentes y verificada en Chromium/Linux.**
  Antecedente: La terminal CLI integrada en la GUI de LANCTL muestra barra de
  scroll, pero fuerza volver a la última línea e impide consultar cómodamente
  la salida anterior. `gui/suite.js`, al consultar `terminal_output`, reemplaza
  el texto y ejecuta siempre `host.scrollTop=host.scrollHeight`, incluso si
  no llega texto nuevo. El usuario informa del comportamiento en la terminal
  alojada en la propia interfaz, no en una consola externa.
  **Modificación prevista:** seguir la salida solo si la vista estaba al final
  antes de actualizar; si el usuario sube, conservar su posición mientras
  llegan datos o se realizan consultas vacías. Reanudar el seguimiento al
  volver al final y ofrecer una acción explícita para ir a la última línea.
  Revisar el recorte actual a 20.000 caracteres para conservar el anclaje de
  lectura cuando desaparezca contenido antiguo, sin crecimiento ilimitado;
  evitar reemplazar el DOM innecesariamente y perturbar la selección de texto.
  **Criterio de cierre:** comprobar scroll manual con ratón y teclado mientras
  hay salida continua, consultas sin datos, selección/copia, recorte de historial
  y retorno al final; seguimiento automático correcto solo cuando corresponde.

- [ ] **P100 · Alta · Internacionalización integral CLI/TUI/GUI y catálogos
  estructurados · Migración funcional ampliada; certificación nativa
  pendiente.** Ampliación acordada el
  **27/10/2026**: centralizar todos los textos visibles de LANCTL, LANIP,
  LANWIRE, LANRACK, LANACCESS y LANMON, incluidos arranques directos, alias
  `als`/`lanwre`, servicios compartidos, terminal integrada y aportaciones de
  plugins. Cubrir CLI, TUI y GUI: ayudas generales y de subcomandos, etiquetas,
  títulos, menús, botones, placeholders, tooltips, accesibilidad, tablas,
  estados vacíos, confirmaciones, validación, progreso y mensajes dinámicos.
  Las modalidades no disponibles deben identificarse como tales en la matriz,
  sin presentar una sección vacía como cobertura completa.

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

  **Diagnóstico comprobado — 27/10/2026:** `shared/i18n.py` contiene 67 claves
  inglesas y 67 españolas; el archivo local
  `data/lc/config/languages/english.lang` contiene 54, con 13 ausentes del
  formulario de alta manual. El registro local enumera solo inglés; el español
  existe en fuentes pero no como catálogo instalado. La recuperación desde el
  inglés integrado cubre esas 13 claves, no los textos todavía sin clave.
  Hay literales fuera del sistema en `bootstrap/lanctl.py`,
  `bootstrap/lanmon.py`, `apps/rack/cli.py`, `apps/ip/interfaces/tui/main.py`,
  `apps/wire/tui/help.py`, `apps/suite/gui.py`, `gui/index.html` y
  `gui/monitor-support.js`, entre otros. La cobertura actual se calcula contra
  `ENGLISH_STRINGS`: un 100 % de ese conjunto no acredita cobertura del programa.
  Las cuatro pruebas actuales de `tests/test_i18n.py` cubren inicialización,
  fallback, placeholders y registro, sin recorrer todas las interfaces.

  **Inventario estático inicial — 27/10/2026:** disponibles
  [alcance y matriz de interfaces](P100-STRING-SCOPE.md),
  [resumen generado](P100-STRING-SUMMARY.md),
  [ocurrencias trazables](P100-STRING-INVENTORY.csv) y
  [manifiesto de fuentes](P100-STRING-FILES.json), reproducibles con
  `python3 tools/generate_string_inventory.py` y su opción `--check`.
  Se añade [mapa preliminar sin idioma](P100-STRING-MAP.lang), con las
  31.902 ocurrencias del CSV actual, IDs provisionales por ocurrencia,
  origen, texto original, decisión pendiente y clave de destino por asignar.
  Es un documento de inventario no instalable (`meta.code: null`), no un
  catálogo público; conserva claves existentes y datos técnicos sin traducir.
  Formato simplificado v2: `LAUNCHERS` contiene los seis launchers con
  `CLI`/`TUI`/`GUI` y pares directos identificador/texto; `PENDING_ASSIGNMENT`
  conserva las ocurrencias de destino sin resolver. Ubicaciones, clasificaciones
  y decisiones se mantienen en `P100-STRING-MAP-SOURCES.json`, con los mismos
  identificadores provisionales y sin pérdida de entradas.
  Generador `tools/generate_string_map.py`, con protección contra sobrescritura
  de asignaciones manuales; formato y límites en el documento de alcance.
  Se incluyen fuentes Python, frontend, plugins y empaquetado; se separan
  prototipos y componentes compartidos. El estado actual ya incluye inglés y
  español de 67 claves en `bundled/languages`; el hallazgo previo de ausencia
  de español se refería al catálogo instalado local. Los recuentos incluyen
  valores técnicos y repeticiones: no equivalen a claves traducibles.
  Pendiente revisión semántica, atribución de consumidores y contraste con
  pantallas/flujos Windows/Linux antes de declarar completo el inventario
  funcional. P100 mantiene su estado pendiente.

  **Actuación iniciada — 27/10/2026:**
  [plan de ejecución](P100-ACTION-PLAN.md) y
  [revisión preliminar](P100-PRELIMINARY-REVIEW.md). Lector v1/v2 estricto,
  catálogos oficiales estructurados inglés/español, fallback compatible con
  personalizaciones, exportación v2 y recurso frontend reproducible. Migradas
  ayudas de launchers, consola común, partes CLI/TUI/GUI y ajustes compartidos.
  GUI recibe el catálogo por bootstrap con bindings explícitos y escape de
  textos al generar HTML; no traduce arbitrariamente datos ni salida técnica.
  Se mantienen el inventario y mapa preliminares como fotografías históricas.
  El informe y CSV residual identifican el trabajo de migración restante;
  no confundir la paridad de claves con cobertura funcional de toda la suite.
  La estética y certificación de instalables se mantienen pendientes.

  **Continuación — 27/10/2026:** migración de ayudas avanzadas, preguntas,
  estados, TUI, GUI, informes y metadatos visibles. Catálogos de 2.470 claves,
  con auditoría de consumidores y exclusiones técnicas documentadas en la
  revisión preliminar. Logs canónicos, IDs TUI estables y parámetros/DOM
  preservados. Pendientes los recorridos nativos y estética; no se confunde
  la auditoría estática con certificación de todos los flujos de instalación.

  **Contrato de catálogo propuesto:** JSON `.lang` con `schemaVersion: 2`
  entero, metadatos `code`, `name`, `nativeName`, `region`, `version` y `author`,
  sección global `shared` y sección `launchers`. Cada launcher tendrá `shared`
  para textos propios reutilizados y `CLI`, `TUI`, `GUI` para textos específicos,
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
        "GUI": {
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
     Validar ayudas, errores y flujos CLI, TUI y GUI de los seis launchers,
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

  **Avance 07/11 — descubrimiento compartido:** el servicio
  `shared_provisional_workspace` permite localizar/incorporarse al borrador
  vigente del principal mediante un índice versionado y bloqueo entre procesos.
  Conserva borradores tras caída de propietarios; un cierre confirmado permite
  iniciar otro sin borrar el anterior. Rechaza sesiones desconocidas/no GUI,
  incorporación durante una decisión de cierre y referencias corruptas/ausentes.
  **22 pruebas correctas**, incluida convergencia desde dos procesos Python.
  No cambia configuración global ni adopta inventario local. Sigue pendiente
  conectar este servicio a arranque, selección, operaciones y cierre GUI P99;
  este avance no activa por sí solo el entorno provisional en las ventanas.

  **Avance 07/11 — contexto de las operaciones:** `provisional_operation`
  vincula ahora los servicios que consultan `load_config()` al borrador durante
  toda la operación y restaura el contexto al terminar o fallar. Rechaza mezclar
  el borrador con otro proyecto ya en curso. Pruebas con APIs reales LANIP
  (crear/editar/eliminar) y LANWIRE (crear/leer), conservando inventario local y
  configuración: **41 correctas, una omitida**, junto a las regresiones de
  propietarios, workspace y sincronización. Sigue pendiente activar esta guarda
  desde el ciclo GUI y completar cierre/guardado P99; no se cambia automáticamente
  el entorno de las ventanas existentes.

  **Avance 07/11 — ámbito de preferencias:** corregido un fallo reproducido al
  guardar configuración dentro de una operación provisional: las rutas privadas
  de credenciales y registros se copiaban a las preferencias globales. Ahora
  conserva las rutas globales vigentes si no se editaron expresamente, incluso
  tras guardados repetidos o cambios desde otra ventana. El contexto operativo
  mantiene sus rutas de borrador. **43 pruebas correctas, una omitida** en el
  conjunto relacionado; detalles en BACKLOG-VERIFICATION. Sigue pendiente la
  integración automática GUI y el ciclo completo de cierre/guardado P99.

  **Comprobación del 26/10/2026:** prueba aislada con configuración y datos
  temporales, `activeProject=None`: bootstrap y `project_call(...,
  'project_state', [])` correctos en LANCTL, LANIP, LANWIRE, LANRACK, LANACCESS
  y LANMON. En LANIP, `project_call(..., 'scan_network', ['fast'])` ejecuta
  el recorrido de servicio/CLI con descubrimiento simulado, devuelve el equipo
  descubierto y mantiene la ausencia de proyecto. `require_project` compara
  la identidad mostrada con la vigente; no exige por sí mismo un VLF abierto.
  Prueba exploratoria `/tmp/test_lanctl_no_project_audit.py` y regresiones
  `tests/test_project_sync.py`, `tests/test_diagnostics.py`: **29 correctas,
  1 omitida**. No prueba tráfico real, el puente pywebview nativo ni todas las
  acciones. Por tanto, no confirma un bloqueo general por falta de proyecto;
  P90 sigue siendo una posible causa del fallo observado en GUI.
  **Criterio de cierre:** matriz de acciones con/sin proyecto para cada
  launcher, creación/edición/eliminación y escaneo nativo sin VLF, y posterior
  guardado verificados; controles habilitados en el entorno provisional con
  permisos y validaciones vigentes, conservando aislamiento y guardas.
  **Auditoría en servicios (04/11):** matriz permanente de seis launchers sin VLF
  para bootstrap, project_state mediante project_call y preferencias; LANIP crea,
  edita y elimina manualmente, rechazando contexto obsoleto. Con sincronización
  y cierre: 37 pruebas correctas, una omitida. No acredita puente Qt nativo.
  El entorno actual usa los almacenes configurados y no tiene aislamiento
  provisional explícito; workspace_is_dirty devuelve False sin projectWorkspace.
  Por ello no basta habilitar botones: falta separar datos y coordinar P99.
  **Base de aislamiento (04/11):** nuevo servicio explícito de workspace
  provisional con UUID, inventarios vacíos independientes, rutas de monitor y
  credenciales propias, hash inicial y reapertura sin reiniciar datos. No cambia
  configuración ni se activa aún automáticamente en GUI: falta integrar selección,
  guardado como VLF y ciclo compartido de último propietario con P99.
  Guardado explícito del provisional a VLF implementado con locks, verificación
  y reapertura comparando fingerprint de red/grupos/físico. Excluye credenciales
  y logs privados, no activa ni limpia el origen y no sobrescribe destinos.
  La integración de selección/último propietario y GUI sigue pendiente.
  Registro provisional de propietarios enlazado a sesiones vivas del coordinador
  y al usuario del SO; una reserva de cierre serializa solicitudes, bloquea
  incorporaciones/escrituras cooperativas y puede cancelarse sin perder datos.
  Falta confirmar el cierre nativo y conectar este protocolo con las ventanas.
  Preparación/finalización del cierre añadidas al servicio: solo el último dueño
  con cambios pide decisión; guardar verifica VLF, fallo permite cancelar/reintentar,
  descarte retira el entorno activo conservando archivos para recuperación.
  La ventana debe confirmar su destrucción antes de liberar al dueño; GUI pendiente.

- [ ] **P99 · Alta · Protocolo de cierre implementado en servicios; integración GUI y validación de último propietario pendientes.** Al cerrar la **última pestaña del entorno
  LANCTL**, si se está trabajando sin proyecto y existen modificaciones sin
  guardar, consultar: **«¿Seguro que no quieres guardar todas las modificaciones
  en un proyecto?»** Ofrecer **Guardar como proyecto**, **Descartar y cerrar**
  y **Cancelar**. Al cerrar pestañas intermedias, mantener el entorno compartido
  disponible para las restantes sin lanzar prematuramente esta confirmación.
  Verificar cómo se corresponden las pestañas del entorno con las ventanas
  y procesos reales de los launchers para detectar el último propietario.
  Guardar debe permitir elegir nombre y destino y conservar conjuntamente
  todos los datos del entorno incluidos en el contrato de proyecto, no solo
  los de la última vista. Si se cancela el selector o falla el guardado,
  conservar los cambios y permitir continuar trabajando. Descartar afecta
  únicamente al entorno provisional, sin borrar proyectos ni datos ajenos.
  Sin modificaciones pendientes, cerrar sin esta pregunta.
  Coordinar el estado de cambios y la decisión entre launchers para impedir
  confirmaciones duplicadas, cierres simultáneos que pierdan cambios y
  escrituras posteriores a la confirmación. Reutilizar el ciclo de cierre
  compartido cuando corresponda, manteniendo el comportamiento de proyectos
  ya abiertos y sin incluir credenciales/configuración privada en el VLF.
  **Corrección 07/11 — decisiones sustituidas:** una nueva preparación de cierre
  invalida la resolución anterior y sus referencias de guardado. Se reprodujo
  que «descartar», seguido de otra consulta o de un guardado fallido, permitía
  confirmar indebidamente el cierre con el descarte antiguo. Ambas regresiones
  comprueban ahora rechazo de la confirmación, cancelación y conservación del
  inventario. Conjunto relacionado: **45 correctas, una omitida**. Sigue pendiente
  conectar este protocolo con las ventanas y verificar el cierre nativo real.
  **Corrección 07/11 — archivo guardado antes de confirmar:** el protocolo
  comprueba también que el VLF guardado conserve su huella SHA-256. Antes podía
  confirmar el cierre aunque ese archivo se hubiera eliminado o sustituido.
  Ahora rechaza esos casos sin retirar al propietario ni perder el borrador;
  permite cancelar y continuar. Lectura por bloques de 1 MiB. Regresiones y
  conjunto relacionado: **47 correctas, una omitida**. No certifica todavía
  el recorrido nativo ni protege frente a cambios externos posteriores al cierre.
  **Avance 07/11 — validación antes de destruir la ventana:** añadido
  `validate_provisional_close`, que comprueba la decisión, propietario, cambios
  y VLF conservando la reserva y el propietario. La confirmación final reutiliza
  las mismas comprobaciones para detectar cambios posteriores a la validación
  previa. Cancelar sigue siendo posible si la ventana no llega a cerrarse.
  **48 pruebas correctas, una omitida**; servicio preparado, conexión al ciclo
  nativo GUI todavía pendiente, sin activación automática en ventanas.
  **Avance 07/11 — adaptador de cierre nativo:** NativeClose admite un enlace
  interno ProvisionalClose con una decisión ya preparada por el host. Valida
  tras drenar el RPC y antes de destruir; confirma al propietario solo después
  del evento closed. Si la ventana permanece abierta tras un fallo/rechazo,
  cancela la reserva y conserva los errores originales. El enlace se consume
  para exigir una nueva decisión en el reintento. **73 correctas, una omitida**
  en el conjunto de cierre/contexto, con eventos de ventana simulados y
  coordinador/archivos reales temporales. Falta que el host active el borrador,
  resuelva su diálogo y asigne el enlace; aún no es el recorrido Qt completo.
  **Validación 09/11 — adaptador con Qt real:** nuevo smoke acotado a una sola
  ventana WebView, con RPC, recibo state y evento closed reales. Cuatro ejecuciones
  correctas: último propietario con guardar/reabrir VLF, descarte, propietario
  intermedio con otra sesión registrada y rechazo de cierre con recuperación.
  Datos temporales y sin red; no sustituye la integración con páginas/dialogos
  de los launchers ni prueba dos ventanas/procesos. QtWebEngine emite un aviso
  de limpieza de perfil, documentado en BACKLOG-VERIFICATION. P98/P99 sigue abierto.
  **Criterio de cierre:** pruebas con una y varias pestañas/launchers, cambios
  en distintas aplicaciones, cierre intermedio y último cierre, guardado y
  reapertura íntegra, descarte, cancelación, fallo de guardado y cierres
  concurrentes; comprobar que el entorno sin cambios no pregunta.

- [ ] **P97 · Alta · Pendiente de reproducción y corrección.** Al detectar
  un error en un launcher y pulsar **«Report a bug»**, si LANMON ya está
  abierto, el usuario observa que no se trae al frente con el formulario de
  reporte. El alcance comunicado es cualquier launcher; queda por verificar
  la matriz de interfaces y estados de ventana. No se ha confirmado todavía
  si el formulario llega a abrirse en segundo plano o tampoco se abre.
  **Resultado esperado:** reutilizar la instancia de LANMON disponible,
  restaurarla si está minimizada, traer su ventana al frente y abrir/enfocar
  el formulario de reporte con el error, launcher, proyecto y sesión de origen
  correctos. Evitar instancias duplicadas y conservar un borrador existente
  sin sobrescribirlo silenciosamente.
  **Investigación prevista:** revisar la entrega de la solicitud entre
  launchers y LANMON, su recepción en una instancia abierta y las operaciones
  nativas de restauración, activación y foco. Respetar las restricciones del
  gestor de ventanas; si impiden activarlo, indicar de forma visible que el
  reporte está preparado y permitir acceder a él.
  **Criterio de cierre:** probar desde los launchers afectados con LANMON
  cerrado, abierto detrás de otra ventana y minimizado, con y sin borrador;
  verificar formulario visible, foco y contexto del error correctos en Linux
  y Windows, sin pérdida de borradores ni envío automático del reporte.
  **Avance en fuentes (04/11):** el segundo arranque de LANMON ahora entrega a
  la instancia existente la vista pedida y sesión de origen, en vez de perder
  el formulario al limitarse a enfocar la GUI. Comando local restringido a LANMON
  GUI y al mismo principal. Receptor restaura/muestra ventana y solicita la vista;
  el frontend conserva un borrador existente y avisa. 41 pruebas correctas, seis
  omitidas, y sintaxis JS comprobada. Pendientes recorrido visual/foco nativo,
  y borradores en navegador; P97 sigue abierta. El reporte ahora filtra por sesión
  antes del límite de registros y conserva proyecto/launcher del origen aunque
  LANMON esté mostrando otro proyecto. Regresiones con 501 registros posteriores
  de otra sesión y conservación del catálogo de sesiones.
  Si LANMON ya está preparado, la petición se entrega directamente y se espera
  acuse, sin crear proceso duplicado. Un fallo de entrega vuelve a la GUI origen
  como diagnóstico, en vez de quedar oculto en un segundo proceso. Comprobados
  éxito/fallo con sesiones reales; foco/ventana nativa aún pendientes.
  Las peticiones iniciales y recibidas se serializan en el frontend: dos
  solicitudes simultáneas no cambian el origen del primer formulario. Lógica
  de borrador abierto/cerrado y foco de campo comprobada con Node/DOM simulado,
  sin certificar navegador o foco del sistema. Se elimina el timer extra de arranque.

- [x] **P96 · Media · Corregida en fuentes y verificada en Chromium/Linux.**
  Solicitud original: Reubicar el botón **«Nuevo grupo»** de
  LANIP: retirarlo de la cabecera superior global y situarlo en las barras
  inferiores de acciones del inventario, junto a los controles de elementos
  y grupos. El usuario aporta una captura con el botón señalado y una flecha
  hacia la zona del inventario. La posición exacta se ajustará a esa barra
  contextual, evitando confundirla con el pie informativo global.
  Evidencia en fuentes: `gui/index.html` lo coloca junto a Configuración;
  `gui/lanip-controls.js` contiene su acción y `gui/lanip.css` sus reglas de
  cabecera y visibilidad. Conservar la creación de grupos de elementos,
  validaciones y restricciones existentes de modo remoto/disponibilidad;
  actualizar los estilos dependientes de su posición en la cabecera.
  **Criterio de cierre:** acción disponible en la barra del inventario,
  ausente de la cabecera global, accesible con teclado y visible sin recortes
  en tamaños admitidos; creación y restricciones verificadas sin duplicar
  controles ni cambiar la pertenencia de los elementos a grupos.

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

- [ ] **P94 · Media · LANCTL/GUI integrado y verificado en fuentes; pendientes
  certificación de distribución y alcance transversal.**
  **Actualización expresa del usuario — 27/10/2026:** incluir el rediseño de la
  ventana de Settings de LANCTL/GUI en la lista de tareas pendientes. El diseño
  de referencia aprobado es el prototipo GUI con pestañas por categorías,
  cuadros de texto, casillas, listas desplegables y otros controles adecuados,
  abierto como subventana dentro de LANCTL al pulsar Configuración.
  Mantener todas las opciones editables pertinentes del catálogo real, con
  búsqueda, validación, guardado, cancelación y protección de cambios pendientes.
  Hay una implementación local y pruebas registradas en el bloque del
  27/10/2026; eso constituye avance y no el cierre de la tarea. Queda revisar
  el resultado con el usuario en la GUI real, resolver los ajustes visuales o
  funcionales detectados y validar temas, tamaños, accesibilidad y distribución.
  Revisar también las pantallas y formularios de ajustes
  de las aplicaciones para proponer una presentación coherente: agrupación
  por secciones, jerarquía visual, tipografía, espaciado, alineación de campos,
  controles y botones, estados de validación y adaptación al tema y al tamaño
  de ventana. Presentar una propuesta visual representativa antes de extender
  el diseño al conjunto. Mantener las opciones pertinentes para cada interfaz,
  su significado, validación y persistencia, incluido el filtrado resuelto en
  P69. Coordinar con P92 la apariencia de los iconos si se acuerda adaptarlos.
  **Ajuste solicitado e implementado — 05/11/2026:** Idioma en
  LANCTL/GUI debe ser un desplegable. `localization.language` recibe opciones
  desde los catálogos cargados por LanguageManager, con nombre nativo y código;
  no hay una lista fija de idiomas. **Formato aprobado por el usuario:**
  `nombre nativo (código)`, por ejemplo `English (en)`, `Español (es)` y
  `Français (fr)`. Aplicarlo también a los idiomas incorporados posteriormente,
  usando sus metadatos. Conserva el valor y el servicio de guardado
  existentes. Cinco pruebas del formulario y comprobación Qt real de LANCTL
  correctas: el control es un select con opciones. Pendiente incorporación al
  instalable y revisión del resultado por el usuario; no cierra el resto de P94.
  **Criterio de cierre:** alcance y propuesta visual concretados con el usuario;
  pantallas incluidas revisadas en temas disponibles y tamaños de ventana
  admitidos, con campos legibles, foco visible, navegación por teclado y
  guardado/cancelación funcionando sin regresiones.

- [x] **P93 · Media · Implementada en fuentes y verificada en Chromium/Linux.**
  Solicitud original: Mejorar la identificación de sesiones en
  LANMON: sustituir el código HEX como etiqueta principal de la lista por
  la fecha y hora de inicio de la sesión/tanda de registros, por ejemplo
  `26/10/2026 · 21:41:36`. Mostrar la hora local y hacer identificable la zona
  horaria. Conservar el identificador técnico original como valor de selección,
  en persistencia, filtros, correlaciones y diagnósticos; permitir consultarlo
  o copiarlo desde el detalle. Distinguir sesiones que empiecen en el mismo
  segundo mediante un sufijo corto del ID cuando sea necesario.
  Revisar tanto el selector de actividad como el de sesión de origen del
  reporte en `gui/monitor-support.js` y la fuente de sus metadatos. Usar el
  inicio real cuando exista; si solo se conoce el primer registro conservado,
  indicarlo como tal y no presentarlo como inicio confirmado. Para sesiones
  antiguas sin fecha fiable, conservar una etiqueta alternativa con su ID.
  **Criterio de cierre:** etiquetas legibles y coherentes entre vistas,
  orden cronológico por fecha real, selección estable tras refrescar y
  filtros/reportes asociados al mismo ID; comprobar sesiones simultáneas,
  históricas sin fecha y presentación de zona horaria.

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
  cinco temas en [ICON-THEME-PROPOSAL.md](ICON-THEME-PROPOSAL.md). Se recomienda
  adaptar símbolos internos con tokens y conservar los iconos del sistema.
  No se han modificado recursos ni aprobado un recoloreado general.
  **Siguiente paso:** elegir variante y revisar una muestra visual, conservando identidad y
  contraste; si se aprueba, validar el cambio de tema en ejecución y en
  distribuciones compiladas de Windows y Linux, con límites documentados.

- [x] **P91 · Media · Implementada en fuentes y verificada en servicios/Chromium Linux;
  selector manual y Windows pendientes.** Solicitud original: Añadir en **LANCTL → Projects** un botón
  para seleccionar y asignar la carpeta predeterminada de almacenamiento de
  proyectos. El usuario ya ha creado una carpeta en Linux que desea asignar;
  su ubicación concreta no se ha comunicado y debe elegirse desde el selector.
  Mostrar la ruta efectiva y conservar la elección entre reinicios mediante
  la configuración compartida `projectsDirectory`, ya existente, evitando
  crear una preferencia distinta por interfaz. Mantener el soporte de rutas
  relativas en Linux; verificar su resolución actual y mostrar claramente la
  ubicación resultante para evitar ambigüedad.
  En Windows, el modo automático debe respetar la carpeta Documentos del
  usuario, incluida su redirección, con subcarpeta `LanCTL`; no fijar una ruta
  bajo `C:/Windows/Users`. Permitir restaurar la ubicación automática.
  La elección cambia el destino predeterminado, sin mover proyectos existentes
  ni cambiar la ruta de un proyecto ya abierto. Validar la carpeta y sus
  permisos, permitir cancelar sin cambios y comunicar errores con su origen.
  **Criterio de cierre:** seleccionar una carpeta existente desde Projects,
  reiniciar y comprobar que los proyectos nuevos usan esa ubicación en Linux
  y Windows; verificar rutas relativas, cancelación y restauración automática.
  La implementación deberá revisar/reutilizar `select_project_directory` y
  `core/projects/paths.py`. Prioridad media provisional; P90 puede impedir
  verificar las operaciones de proyecto en la GUI nativa.

- [ ] **P90 · Crítica / bloqueante · Argumentos y bloqueo de cierre Qt corregidos en fuentes; matriz completa y distribución pendientes.** Fallo del puente
  GUI al invocar `GuiSupportMixin.project_call` en Linux x86_64, versión
  `0.3.4-alpha.1`. El usuario informa de un error con el simple arranque.
  El diagnóstico aportado muestra repetidamente
  `missing 3 required positional arguments: 'expected', 'method', and 'arguments'`
  en LANCTL, LANIP y LANMON; durante el escaneo de LANIP también aparece
  `missing 2 required positional arguments: 'method' and 'arguments'`.
  Un intento de guardar proyecto registra el mismo fallo, por lo que la
  incidencia afecta a operaciones básicas.
  Evidencia: informe «LANCTL · Diagnóstico» generado el 26/10/2026 a las
  20:44:11 UTC; errores de GUI entre las 21:36 y 21:41 según el registro local.
  No se incorpora el registro bruto ni los identificadores de sesión al repositorio.

  **Persistencia y alcance comunicados — 26/10/2026:** el usuario vuelve a
  informar del mensaje exacto de los tres argumentos y señala que persiste
  en **todas las opciones de las interfaces**. Elevar a bloqueante por el
  alcance transversal observado; no limitar la investigación a escaneo,
  guardado o cierre. Este alcance es comunicado por el usuario, pendiente de
  reproducción nativa por acción y launcher. Las pruebas directas de servicios
  que pasan argumentos correctamente (incluidas las de P98) no acreditan que
  el puente real de la GUI funcione. Este era el estado anterior a la corrección del puente documentada arriba;
  se conservan los hallazgos y requisitos originales para verificar el cierre completo.

  **Ampliación comunicada — 26/10/2026:** al intentar cerrar las ventanas
  de los distintos launchers aparece el mismo error de los tres argumentos;
  el usuario observa el problema en todas las ventanas. Registrar este caso
  dentro de P90, sin atribuir todavía una causa distinta ni dar por reproducida
  toda la matriz. El flujo de cierre usa acciones del puente como
  `project_state`, `save_project` y `request_close`; determinar cuál falla en
  cada recorrido. El impacto incluye impedir el cierre normal y comprometer
  el flujo de decisión de guardado, sin evidencia actual de pérdida de datos.

  **Resultado esperado:** abrir las interfaces y ejecutar sus operaciones de
  proyecto, incluido escanear y guardar, sin errores de argumentos del puente.
  **Investigación y modificación previstas:** reproducir en la GUI nativa de
  Linux; revisar la exposición del método heredado de `GuiSupportMixin` por
  pywebview y el paso de los tres argumentos desde `gui/app.js`,
  `gui/launcher.js` y `gui/suite.js`; corregir la causa conservando la validación
  de identidad de proyecto y la compatibilidad del contrato. La firma Python
  actual exige esos tres argumentos y los adaptadores JS inspeccionados los
  envían explícitamente; esto no demuestra todavía dónde se pierden.
  **Criterio de cierre:** arranque, carga/refresco, escaneo, guardado/reapertura
  y cierre normal verificados en Linux nativo para los seis launchers, con
  y sin proyecto y con cambios pendientes; comprobar guardar, descartar y
  cancelar según el flujo aplicable, además de cierres con otras ventanas
  abiertas. Añadir regresiones del puente sin relajar las guardas de contexto
  de proyecto; coordinar la validación con P99.

  **Preparación de verificación 04/11/2026:** el script nativo existente
  `tests/gui_project_bridge_smoke.py` admite ahora `--launcher` para abrir
  únicamente una ventana de prueba. Sin el argumento conserva las seis ventanas
  y las comprobaciones compartidas P88/P103. Su resultado distingue contexto
  entre ventanas y ajustes, y declara explícitamente que no prueba escaneo ni
  decisiones de cierre. `--help` (salida 0), opción inválida (salida 2), Ruff y
  formato comprobados sin importar Qt ni abrir ventanas. El recorrido nativo
  modificado no se ha ejecutado: RAM disponible 127 MiB y swap llena.
  Esto facilita dividir la comprobación del puente, pero no sustituye la matriz
  funcional ni permite cerrar P90/P88. Guardar/descartar/cancelar y escaneo nativo
  continúan pendientes, junto con el recorrido de sincronización entre ventanas.

  **Verificación parcial actual 05/11/2026:** smoke Qt offscreen real correcto
  en cada uno de los seis launchers por separado y en recorrido conjunto. En
  todos pasan project_state y las guardas de contexto/destino privado. El conjunto
  verifica convergencia al cambiar entre dos VLF y apertura de Settings LANCTL.
  No registra sesiones GUI como un arranque normal ni prueba escaneo, decisiones
  de cierre o instalables. El apagado conjunto emite un aviso de perfil WebEngine
  pendiente de clasificar en P115. P90/P88 continúan abiertas por su alcance completo.

  **Corrección de cierre (05/11/2026):** nuevo recorrido con VLF temporal
  y cambios pendientes reproduce un bloqueo distinto del error de argumentos:
  la ventana se destruye dentro del RPC, pero un hilo no daemon de pywebview
  sigue esperando el retorno de JavaScript; el proceso no termina. Corregido
  en los seis adaptadores mediante preparación, recibo por estado nativo y espera
  acotada del hilo que devolvió esa preparación antes de destruir la ventana.
  Conserva la guarda de proyecto, las funciones Python anteriores y el diagnóstico
  original. Fallar al destruir un launcher restaura su guarda de confirmación.
  **Resultado:** 97 pruebas correctas y dos omitidas; 13 recorridos Qt offscreen
  correctos con salida 0, sin hilos nuevos no daemon pendientes: guardar/cancelar
  en los seis launchers y descartar en LANIP. Guardar verifica reapertura y datos;
  cancelar conserva la ventana, el borrador y los datos del proyecto. Se permite
  el historial de auditoría, que actualiza VLF sin guardar el inventario.
  **Pendientes:** escaneo nativo, cierre con varios propietarios, ciclo del
  entorno provisional P98/P99, gesto nativo del gestor de ventanas, Windows,
  instalables y revisión humana. El aviso Qt de perfil al salir persiste como
  observación P115; no se confunde con el bloqueo de hilo ahora corregido.

  **Contexto separado:** el informe incluye fallos anteriores de arranque con
  petición de instalar `.[gui]` y una advertencia TUI al consultar ARP. Después
  consta apertura de GUI. No se confirma que estos avisos tengan la misma causa
  que P90. Faltan pasos exactos de reproducción y traceback para determinarla.

## Estado vigente — 24/10/2026, auditoría de datos y tareas

Se revisan persistencia, proyectos compartidos, monitor, secuencias, procesos,
plugins, acceso remoto y coordinación. **12 hallazgos nuevos: 1 Crítico, 7 de
gravedad Alta y 4 de gravedad Media; 15 observaciones reproducidas en datos temporales.**
No son correcciones implementadas ni una certificación estable. Las fuentes y los
recursos visuales de GUI-DESIGN permanecen iguales al commit examinado
`9f0722c8f15c03cd55e80ac5d6809b94b3db6bf0`.

Informe, escenarios, archivos, impacto y pruebas requeridas:
[DATA-TASKS-AUDIT-2026-10-24.md](DATA-TASKS-AUDIT-2026-10-24.md).
Los cierres anteriores conservan su alcance; estos hallazgos amplían las rutas y
los escenarios comprobados. Se anteponen las pérdidas de datos y mezclas de
contexto a nuevas funcionalidades. **Primera corrección recomendada:
REF-ACCESS-wol-permissions; después REF-DATA-import.**

El usuario precisa que la revisión solicitada buscaba evaluar migrar el proyecto
a otro lenguaje. Solicita añadir todos los fallos al backlog y comparar C#/.NET,
Rust y Go, además de una arquitectura multilenguaje sincronizada y bibliotecas
Python propias escritas en C/C++. La entrega es de análisis y documentación; no inicia estas
correcciones ni una reescritura. Véase
[LANGUAGE-MIGRATION-ASSESSMENT-2026-10-24.md](LANGUAGE-MIGRATION-ASSESSMENT-2026-10-24.md).

| Orden | Pendiente de iniciar | Alcance / dependencia |
| --- | --- | --- |
| 0 | REF-ACCESS-wol-permissions · Crítica | DT-12: `wol.send` permite configurar plantillas y solicitar comandos SSH con credenciales vinculadas; autorización por acción y efectos. |
| 1 | REF-DATA-import · Alta | DT-01: snapshot validado y rollback bajo lock; límites de importación R-03. |
| 2 | REF-DATA-workspace · Alta | DT-02: recuperación de materialización conjunta de devices/grupos/físico/metadatos. |
| 3 | REF-MON-context · Alta | DT-03/04: proyecto solicitado = inventario ejecutado; muestras/estados separados por proyecto, migración explícita. |
| 4 | REF-MON-lifecycle · Alta | DT-05/09: singleton, arranque/parada confirmados y compensación de submit; revisar R-05/06. Depende del contrato de contexto anterior. |
| 5 | REF-DATA-autosave · Alta | DT-07: recuperación del temporizador y escritor terminado antes de cierre; preservar consolas físicas y coordinación GUI-DESIGN. |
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
- [ ] Completar REF-DATA-autosave sin reabrir cambios visuales de GUI-DESIGN.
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
- [ ] MIG-05 · Si se plantea retirar el Core Python, comparar prototipos equivalentes
  en .NET/Rust/Go con VLF, tareas, GUI Windows/Linux y puente de plugins.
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
| Implementadas y verificadas | REF-P84-save-modes; REF-P84-session | Cambios físicos y ciclo de vida CLI/TUI: cierre, cancelación, temporizador y renovación de servicios. VLF guardado en su contexto de origen; base explícita fija; errores y commits parciales conservados. GUI mantiene su propietario independiente. |
| Implementadas; falta certificación nativa/entrega | P70, P73, P85, P75, P88 | Texto/selección del servicio y host GUI sin consola compilados; doble clic y selección compartida verificados en fuentes. El instalable anterior no se ha sustituido. |
| Implementadas y verificadas | REF-P69-settings; REF-P69-remote-lifecycle | Validación/autorización común y recuperación duradera del backend remoto, confirmación de propietario/revisión, parada y cambio de ámbito. Fallos persistentes conservan una reparación pendiente explícita, sin éxito falso. |
| Implementada y verificada | P69 | Preferencias filtradas por interfaz y launcher en consulta y guardado; campos internos ocultos, valores persistentes conservados, CLI compatible y LANWIRE TUI independiente. Sin cambios visuales de GUI-DESIGN. |
| Refactorización previa necesaria | REF-P34-migration → P34 | Adaptar plugins heredados y consolidar confirmaciones entre propietarios. El nuevo runtime no migra ni firma los paquetes existentes. |
| Desarrollo pendiente tras dependencias | REF-P47-interface/P47; REF-P50-session/P50; P71; P72 | Origen TCP/descubridores; snapshot de sesión viva y MCP; cinco páginas; inventario seguro de recursos y desinstalación completa. P71 tiene resueltos el ciclo remoto y la política de preferencias P69. |
| Bloqueo externo confirmado | P40/P42 | No hay editor oficial configurado ni paquetes firmados autorizados. Se mantiene el rechazo de trusted sin firma/confianza. |
| Certificación externa pendiente | P32, parte de P47/P48 y revisión visual nativa | CI de estas fuentes, Windows instalado/portable, Linux, SSH externo, varias NIC y desinstalación con otra cuenta. No equivale a pruebas unitarias ni a compilación. |

Verificación integral de este corte: **1.691 pruebas y 1.008 subpruebas correctas,
una omisión específica POSIX en Windows, cero fallos**. Cobertura con ramas:
**72,4941 %**, superior al umbral de 60 %. **56 regresiones nuevas** de P69,
con 360 subcasos de matriz, incluidas en la integral de 463,94 s. Ruff/formato,
Bandit según CI, pip check/pip-audit, catálogo de 1.623 puntos, referencias e higiene correctos.
Las **1.243 firmas públicas anteriores se conservan idénticas**; dos adiciones,
ninguna retirada. Se mantienen IDs y formatos públicos, opciones CLI y controles
de autorización. No cambia ningún recurso visual de GUI-DESIGN ni la configuración
local del usuario. Los catálogos de usuario omiten los campos ajenos/internos;
los valores almacenados y las rutas locales CLI explícitas se conservan. Evidencia y límites en
[BACKLOG-VERIFICATION.md](BACKLOG-VERIFICATION.md). La versión continúa siendo
`0.3.4-alpha.1`; esto no certifica una nueva entrega estable.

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

Se vuelve a comprobar toda la lista, incluidas las entradas implementadas que
esperan el cierre de GUI-DESIGN. No se inicia una segunda compilación durante
su validación. El usuario confirma que **todavía no existe un editor oficial
configurado**: P40/P42 siguen requiriendo identidad y firma autorizadas.

| Orden | Objetivo / alcance | Archivos previstos | Dependencias e impacto | Riesgo |
| --- | --- | --- | --- | --- |
| 1 | P34: comprobar autorización vigente en cada acceso al Core, invalidar referencias antiguas, propagar revocaciones y separar limpieza de locks. Exponer los límites del runtime trusted heredado. | `core/plugins/manager.py`, `api.py`, nuevo servicio de autorización y regresiones de plugins. | Esperar cierre del build en curso; conservar firmas públicas y autorización explícita. Hilos nativos heredados requieren una migración de runtime, nunca declarar su terminación por quitar callbacks. | Crítico |
| 2 | REF-P47-interface/P47: enumerar redes reales y vincular las sondas a un origen seleccionado. | Servicios de descubrimiento, `core/first_scan.py`, CLI de escaneo y regresiones; adaptador visual coordinado. | Contrato de selección explícita, máscara real, rechazo de interfaz desaparecida; ninguna sonda previa a confirmar. | Alto |
| 3 | P50: contrato de consulta de sesión viva, revisión y datos sin guardar antes del transporte externo. | `core/session.py`, servicios de consulta y adaptador MCP; pruebas de contexto y redacción. | Contexto explícito, revocación y autenticación. La disponibilidad en ChatGPT exige conexión externa real; no se confunde una prueba local con esa certificación. | Alto |
| 4 | P67/P68: comparar Coverage 7.10.6/7.16.2 y Ruff 0.16.2/0.17.0 con Python 3.10 y umbral 60 %. | `pyproject.toml`, documentación de herramientas; entornos de evaluación locales. | Evaluación aislada durante build; suite con ambas versiones sobre las mismas fuentes cuando quede libre. No fusionar PR ni publicar ramas estables. | Medio |
| 5 | P45/P46/P48/P32: contrastar instalación, portable, completado y plataformas con evidencia real. | Empaquetado y pruebas de distribución. | Artefactos de GUI-DESIGN, CMD/Clink y entornos disponibles. Firmas, Linux ARM64 o SSH no disponibles no se certifican. | Alto |

P35/P49/P51/P52/P53/P54 y P66 «Dimensiones» tienen implementación compartida;
su cierre se contrastará con el resultado integral y los artefactos del primer
ciclo. Las decisiones y resultados de este segundo ciclo se añaden a la matriz
de verificación, conservando el historial anterior.

Resultado del segundo ciclo (fuentes): mitigaciones de P34 aplicadas y verificadas
con 119 pruebas; P47 incorpora máscara real y origen ICMP/ARP, con 132 pruebas
y 10 subpruebas. Integración visual P34/P47 aplicada por GUI-DESIGN. P68 revisada:
Ruff 0.17.0 pasa lint/formato y queda fijado en `pyproject.toml`; P67 supera la
comparación integral y fija Coverage 7.16.2. No cambian IDs públicos
ni versión de LANCTL. Los detalles y límites figuran en la matriz de verificación.
P69–P73 fueron incorporadas desde HELP durante este ciclo por peticiones de
anotación. La creación inicial de cuentas de P71.4 se adelanta por nueva petición
humana; el resto sigue pendiente y no se presenta como implementado.

### Estabilización y comprobaciones GitHub — 17/10/2026

El usuario solicita corregir fallos persistentes/intermitentes y preparar la
próxima estable. Se anteponen los fallos reproducibles de seguridad y CI a las
nuevas opciones del instalador. No se cambia la versión ni se publica una estable
durante esta validación.

- [x] Resolver el fallo repetido de `dependency-review`: grafo de dependencias
  desactivado, activado y verificado mediante reintentos reales de las PR 23/25.
- [x] Igualar dependencias de CI y Release (`dev,gui`), conservar JUnit/logs
  incluso al fallar y añadir regresiones Windows Python 3.10/3.11 a CI. Las nuevas
  definiciones pasan en CI 39071429147 sobre `7a60daa`.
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
- [ ] Completar la revisión visual nativa final: interrumpida con Escape por
  el usuario en GUI-DESIGN; no se reanuda ni se marca como aprobada.
  Firmas oficiales y REF-P34-runtime conservan sus bloqueos explícitos.

Estado consolidado el **17/10/2026**; se conserva debajo el historial del 16/10. Los puntos marcados tienen corrección o
verificación local con evidencia en [la matriz de comprobación](BACKLOG-VERIFICATION.md).
La validación de plataformas externas sigue separada; las marcas no equivalen
a certificar instaladores ni sistemas que no se han ejecutado.

## Coordinación no visual AUDITOR — 17/10/2026

Esta revisión complementa el orden histórico del 16/10. El usuario ha encargado
continuar los pendientes disponibles en coordinación con GUI-DESIGN. Se conserva
`experimental-gui` y la versión existente; no se publican ni instalan artefactos.
GUI-DESIGN conserva los archivos `gui/*`, SuiteApi/LauncherApi, `gui_support.py`
y `desktop.py`; AUDITOR desarrolla servicios, datos, CLI/TUI e instalación.

| Tarea | Objetivo y archivos de AUDITOR | Dependencias / impacto | Riesgo | Resultado en fuentes |
| --- | --- | --- | --- | --- |
| P54 | Enlaces compartidos en `core/official_links.py`, `bootstrap/lanctl.py`, Clink y referencias. | Opciones aditivas; sin shell ni destino arbitrario. Desbloquea botones GUI y catálogo de P48. | Bajo | Backend y CLI/TUI verificados; integración visual a cargo de GUI-DESIGN. |
| P35 | Cinco presets y preferencias en `core/gui_preferences.py`, `config.py`, `settings_catalog.py`; lectura de temas activos en `plugins/manager.py`. | Base elegida + tokens/componentes explícitos de plugins; no cambia preferencias guardadas. P34 sigue pendiente para revocación completa entre procesos. | Medio | Persistencia, validación y catálogo comprobados; corregida categoría GUI ausente. |
| P49 | TUI incremental en `apps/monitor/log_tui.py`, `log_stream.py`, `bootstrap/lanmon.py`. | Reutiliza lector, limita lotes y memoria, conserva `--follow`; cierre sin parar tareas. | Medio | Pausa, navegación, filtros y terminal independiente verificados en pruebas enfocadas. |
| P53 | Transporte en `core/activity.py`. | SQLite por propietario, sesión/proyecto explícitos, cursor y últimos registros; conserva mensajes tras cerrar el emisor. | Alto | Verificada escritura desde proceso independiente y lectura desde otro; GUI puede retirar buffer local. |
| P52 | Preparador `core/diagnostics.py` y adaptador `apps/monitor/bug_reports.py`. | Selección acotada, anonimización, agrupación de errores y nueva redacción al exportar; sin proyectos completos ni publicación automática. | Alto | Backend comprobado. Separa el preparador sin red del formulario GitHub; desbloquea esa parte de P50. |
| P51 | Consulta `core/updates.py`. | REST oficial, comparación semántica y canal publicado; caché y reserva entre procesos; tolera fallos. GUI debe invocarlo en worker. | Medio | Verificadas versiones, fallos, recordatorio, concurrencia y validación de enlaces de caché. No instala ni descarga. |
| P66 «Dimensiones» | `core/rack_dimensions.py`, servicios rack/wire, base IDF, modelo NetworkRack y CLI/TUI de LANRACK. | 4–52 U y 10/19/21/23 pulgadas; conserva datos antiguos con advertencias y bloquea reducciones que excluyan equipos. | Alto | Validación y persistencia compartidas comprobadas. La otra entrada P66 «Frentes» conserva su ID y estado. |
| P46 | `plugins/selection.py`, `builtin.py`, `core/installation.py`, instalador. | Selección inicial all/none/individual persistente; tema base obligatorio; actualización conserva elección y permisos. P40 impide certificar uso de trusted oficiales. | Alto | Backend verificado; fuente del instalador preparada, pendiente empaquetado/certificación. |
| P45 | Cinco temas con preview en `packaging/inno/LANCTL.iss`; `setup-defaults` consume el mismo validador. | P35/P46 implementadas en fuentes; actualización no sobrescribe configuración existente. | Medio | Implementación preparada; la compilación/prueba visual del instalador corresponde a integración final. |
| P47 | `core/first_scan.py`, enumeración de interfaces, CLI `list --interface` y transporte ICMP/ARP con origen explícito. | Selección de NIC/rango real, usuario normal y confirmación antes de sondas; adaptador visual en integración. | Alto | 132 pruebas y 10 subpruebas pasan. REF-P47-interface conserva TCP/descubridores y certificación nativa varias NIC/Linux. |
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
  Permisos, formatos y contratos compatibles; recursos y ciclo GUI conservados.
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

- [x] **REF-P84-save-modes · Alta.** Unificar el disparador de cambio físico
  CLI/TUI con GUI. Completada el **22/10/2026**: límite compartido de mutación,
  proyecto/contexto fijados, escrituras detectadas por operación y guardado
  después de liberar locks. `automatic.allChanges` ya llega al VLF desde
  comandos, editores, servicios e importación explícita. Los demás modos no
  se fuerzan; consultas y bases externas no guardan el proyecto. El fallo de
  VLF conserva el cambio y su diagnóstico, pide reintentar el guardado y no
  sustituye una excepción anterior. Archivos: `core/projects/physical_mutations.py`,
  notificación de sesión, servicios físicos, procesador, TUI y adaptador GUI
  no visual. 32 regresiones nuevas; 66 pruebas enfocadas finales y suite
  completa correcta. La validación separó el ciclo de cierre/temporizador y
  renovación de servicios en **REF-P84-session**, completada después. Evidencia:
  [BACKLOG-VERIFICATION.md](BACKLOG-VERIFICATION.md).

- [x] **REF-P69-settings · Alta · Completada en fuentes.** Aplicada el **22/10/2026**
  la separación de preferencias respecto al parser CLI, el contexto fijado por
  adaptador y la validación/autorización del lote antes de escribir. Rechaza
  rutas internas en los editores, valores no finitos, tipos incorrectos y
  ajustes ajenos al launcher. Conserva las opciones clásicas de rutas en CLI
  local; el acceso remoto no hereda esa capacidad. Las ediciones remotas de
  proyecto requieren además `project.manage`. GUI/TUI usan el servicio común;
  se conserva selección compartida, formato y firmas públicas. El backend de
  servicio pide elevación antes de crear almacenes o claves; una denegación ya
  no guarda preferencias ni se anuncia como éxito. El ámbito de datos es local
  a la operación y se transmite explícitamente al proceso hijo.
  Archivos: `core/settings_policy.py`, `settings_catalog.py`, `paths.py`,
  `apps/suite/settings.py`, `apps/access/settings.py`, `processes.py`, `remote.py`
  y adaptadores CLI/TUI/GUI. Verificación y límites en
  [BACKLOG-VERIFICATION.md](BACKLOG-VERIFICATION.md).
  La dependencia de recuperación operativa se cierra con REF-P69-remote-lifecycle:
  compensación comprobada o estado pendiente explícito ante un fallo persistente.
  P69 se completa en su entrada propia; las páginas restantes de P71 siguen pendientes.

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

- [x] **REF-P34-runtime.** Contrato de ejecución con revocación comprobable.
  Separar los plugins con ejecución cancelable en procesos propiedad del host;
  versionar el RPC, permisos por llamada y concesión/revisión de autorización.
  Definir suspensión de nuevas llamadas, retirada de callbacks/funciones,
  cancelación y terminación con plazo, dependencias y confirmación por proceso.
  Nunca mantener locks de registro mientras se invoca `deactivate` de código
  externo. Conservar runtime/API anteriores como compatibilidad explícita con
  sus límites; no anunciar aislamiento para `trusted` en proceso. Impacto alto
  en plugins y contratos, riesgo crítico; condición previa de cierre P34/P50.
  **Completada el 21/10/2026:** API v2 optativa y acotada, terminación con plazo,
  conservación del propietario ante fallo, permisos por llamada y registro
  atómico frente a revocación. 71 regresiones enfocadas y suite integral de
  1.465 pruebas + 648 subpruebas correctas; comprobación real del ejecutable
  empaquetado. Confirmación local por propietario; la migración de paquetes
  y la consolidación global quedan en REF-P34-migration/P34. No se modifican
  GUI-DESIGN, firmas, confianza ni contratos anteriores. Evidencia en
  [BACKLOG-VERIFICATION.md](BACKLOG-VERIFICATION.md).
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

Las marcas históricas de las tareas con alcance GUI/instalador no se adelantan
a la validación final. Evidencia y límites: sección AUDITOR del 17/10 en
`docs/BACKLOG-VERIFICATION.md`; contratos de integración en el informe local
`.tool-reports/gui-auditor-sync.json`.

## Orden de ejecución validado — 16/10/2026

Este orden gobierna las tareas abiertas; los IDs y el historial de las secciones
posteriores se conservan. En cada ciclo se valida y planifica antes de escribir
código, se implementa una sola tarea disponible y se actualiza su evidencia.
Los riesgos de la tabla describen el riesgo de introducir el cambio. Una tarea
bloqueada no impide avanzar otra independiente. GUI-DESIGN estaba inactivo al
comprobar esta planificación; sus archivos conservan cambios sin integrar.

Hallazgos de validación: P40/P42 son una sola incidencia; P44 impedía comprobar
el arranque con datos antiguos; la inicialización completa del layout solo se
invoca en la entrada LANIP, mientras otras GUI usan el gestor directamente.
Por ello la compatibilidad del registro debe resolverse en su límite de lectura
compartido, sin añadir inicializadores a cada interfaz. P34 conserva autorización
y runtimes en memoria por proceso: notificar cambios visuales no basta para
revocar ejecución. Su siguiente revisión debe definir el alcance del cierre de
un plugin `trusted` dentro del proceso y el orden de locks antes de implementar.

| Orden / tarea | Objetivo | Módulos y archivos afectados | Dependencias y conflictos detectados | Riesgo | Impacto / estado actual |
| --- | --- | --- | --- | --- | --- |
| Completada · P44 | Recuperar exclusivamente el registro vacío histórico y conservar rechazos de corrupción. | Plugins/persistencia: `src/lanctl/core/plugins/manager.py`, `src/lanctl/core/data_migration.py` (plantilla ya corregida), `src/lanctl/core/file_transaction.py` (reutilizar); nueva prueba `tests/test_plugin_registry_migration.py`; `errorList.txt`. | Sin bloqueo externo. No duplicar la migración en GUI ni relajar el validador. Compartir el lock de los escritores. | Alto | Arranque antiguo recuperado y verificado. Dependencia satisfecha para P34/P46/P47/P32. |
| 1 · P34 | Aplicar cambios de autorización a gestores/runtimes activos y reflejar estado real. | `core/plugins/manager.py`, `publishers.py`, `api.py`, `events.py`, `functions.py`, `isolated_runtime.py`; `core/session.py`, `coordination.py`; adaptadores GUI y pruebas de plugins/coordinación bajo `src/lanctl/` y `tests/`. | P44 completada permite reproducir actualizaciones desde datos previos. Concretar cancelación de `trusted`, propagación entre procesos, dependencia de consumidores y revocación durante llamadas; las vistas se coordinan con GUI-DESIGN. | Crítico | Seguridad transversal; no basta invalidar una caché ni emitir un evento. Pendiente de validación específica del ciclo de vida. |
| 2 · P40 | Distribuir y verificar los LCP oficiales firmados. | `core/plugins/package.py`, `publishers.py`, `builtin.py`, `bundled/*.lcp`, `bundled/plugin-catalog.json`, herramientas de empaquetado y pruebas de instalación. | Requiere identidad/clave del editor y artefactos autorizados. P34 para certificar revocación en caliente; la firma del paquete puede prepararse en paralelo. No generar una identidad oficial ficticia. | Alto | Desbloquea uso de los cuatro plugins `trusted` y la entrega de P46. Bloqueada externamente para publicar firmas reales. |
| 2 · P42 | Conservar evidencia y seguimiento del bloqueo de mDNS/SSDP. | `docs/BACKLOG.md`, `docs/BACKLOG-VERIFICATION.md`; mismos módulos de P40. | Alias de seguimiento de P40, no una segunda implementación. | Bajo | Se cerrará junto a P40 cuando exista evidencia de instalación real. |
| 3 · P35 | Definir opciones básicas y verificar persistencia/feedback de temas. | `core/plugins/theme.py`, `settings.py`, `core/config.py`; `apps/ip/interfaces/gui/theme.py`; `gui/suite.js`, `suite.css`, `launcher.js`; pruebas de configuración/navegador. | P34 para estado de plugins consistente entre procesos. Acordar catálogo de opciones antes de añadir campos; propiedad visual de GUI-DESIGN. | Medio | Establece el contrato de temas que consumirá P45; evita un estado visual distinto del guardado. Pendiente de diseño acotado. |
| 4 · P46 | Respetar selección de plugins opcionales durante instalación y actualización. | `core/plugins/builtin.py`, `core/data_migration.py`, `LANCTL.spec`, `packaging/inno/LANCTL.iss`, `scripts/build-windows.ps1`, pruebas de distribución. | P44 completada; P40 para entregar plugins `trusted` utilizables. Definir exclusión persistente para que el bootstrap no reinstale lo omitido y preservar el tema base. | Alto | Cambia instalación/primer arranque sin conceder permisos. Antes de P45 y de certificar P47. |
| 5 · P45 | Elegir cinco temas con vista previa sin sobrescribir preferencias al actualizar. | `core/plugins/theme.py`, `core/config.py`, recursos de temas, `packaging/inno/LANCTL.iss`, pruebas de instalación/configuración. | P35 define preferencias y los cinco temas; P46 define qué recursos son obligatorios. Comparte instalador con P46/P47/P48: cambios secuenciales. | Medio | Afecta primer inicio y actualización; no escribir configuraciones con un formato paralelo. |
| 6 · P47 | Abrir LANIP y ofrecer el primer escaneo elegido por el usuario. | `packaging/inno/LANCTL.iss`, `bootstrap/lanip.py`, `apps/ip/interfaces/gui/desktop.py`, `core/config.py`; pruebas nativas/distribución. | P44 completada; contrato de selección de P46; revisar sesión normal frente a instalador elevado y selección de red antes del escaneo. | Alto | Puede iniciar tráfico de red: consentimiento explícito y límites/progreso compartidos. Pendiente. |
| 7 · P54 | Compartir enlaces oficiales entre GUI y comandos CLI/TUI. | `bootstrap/lanctl.py`, `apps/suite/interfaces.py`, `apps/suite/gui.py`, `gui/suite.html`, `suite.js`; servicio de enlaces propuesto; generadores de referencias, `packaging/clink/lanctl.lua` y tests. | No depende de la migración. URLs proporcionadas; no usar shell. Coordinar barra inferior con P53/P52. Antes de la comprobación final de Clink de P48. | Bajo | Añade opciones públicas; conservar las anteriores y salida legible sin soporte de hipervínculos. Pendiente. |
| 8 · P48 | Empaquetar y registrar Clink para el usuario correcto, con desinstalación acotada. | `packaging/clink/lanctl.lua`, `README.md`, `packaging/inno/LANCTL.iss`, `scripts/build-windows.ps1`, `packaging/portable/`, `tests/test_clink.py`, `test_distribution.py`. | P54 para certificar el catálogo final de opciones; instalación puede prepararse antes. Requiere CMD con Clink real y pruebas de actualización, sin registrar en la cuenta administrativa equivocada. | Medio | Afecta PATH/completado y paquetes; no retirar scripts ajenos ni duplicar registros. Pendiente. |
| 9 · P49 | Visor TUI de logs operativo, incremental y acotado, independiente de LANIP. | `apps/monitor/log_stream.py`, `event_view.py`, `interfaces.py`, `bootstrap/lanmon.py`; `core/logger.py`; `apps/ip/interfaces/gui/desktop.py`; pruebas de logs, launcher y terminal. | Reutilizar `LogFollower`, no crear un segundo lector. Definir contrato de origen/sesión que P53 amplía con actividad GUI. Coordinar botón con GUI-DESIGN. | Medio | Debe soportar rotación, pausa, filtros y cierre sin detener tareas; no confundir auditoría VLF con log operativo. Pendiente. |
| 10 · P53 | Trasladar actividad a LANMON preservando origen y retirar el reloj visual. | `gui/suite.js`, `suite.html`; `core/session.py`, `coordination.py`, `logger.py`; `apps/monitor/event_view.py`, `gui_service.py`; pruebas entre procesos. | P49 ofrece visor común. El buffer local de hasta 100 mensajes necesita transporte explícito; no eliminarlo antes de que LANMON reciba esos mensajes. | Alto | Riesgo de perder mensajes o mezclar proyectos. No elimina timestamps ni comandos CLI/TUI. Pendiente, ámbito visual de GUI-DESIGN. |
| 11 · P52 | Preparar reportes revisables y anonimizados desde LANMON. | `core/errors.py`, `logger.py`, `history.py`; servicio de diagnóstico propuesto; `apps/monitor/reports.py`, `gui_service.py`; barra GUI y pruebas de redacción/exportación. | P49/P53 para fuentes/origen compartidos. Servicio de preparación independiente de abrir GitHub; no usarlo como dependencia de red de P50. Agrupar errores sin recursión de notificaciones. | Alto | Maneja datos potencialmente privados; excluir secretos y publicar solo mediante revisión humana. Pendiente. |
| 12 · P51 | Avisar de versiones estables superiores con consultas limitadas y tolerantes a fallos. | `infrastructure/distribution/release.py`, `core/config.py`, `core/session.py`, GUI de ajustes; servicio de consulta propuesto y pruebas de versiones/red/caché. | Reglas de canal existentes; un sufijo histórico no determina por sí solo estabilidad. Separar comparación semántica del nombre del artefacto y del orden de publicación. No requiere P50. | Medio | Arranque, red y preferencias; ningún instalador se descarga ni ejecuta. Sincronizar la versión de la futura entrega antes de publicarla. Pendiente. |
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

Resultado del ciclo: **P44 completada y verificada en fuentes**, sin ampliar el
alcance ni modificar interfaces de GUI-DESIGN. Su dependencia de arranque queda
satisfecha para P34, P46, P47 y P32; estas tareas conservan sus otros requisitos.
No apareció un problema estructural nuevo que obligara a detener P44 y crear
una refactorización. **Siguiente tarea recomendada: P34**, comenzando por validar
revocación, ciclo de vida de runtimes y orden de locks antes de implementar.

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

## Incidencia reportada: activación de Wake-on-LAN en la GUI

- [x] **P05.** Investigar y corregir el flujo de activación de Wake-on-LAN cuando se
  conceden los permisos y se autoriza la ejecución `trusted`, pero la GUI
  devuelve un error de confianza del editor.

Estado: **flujo corregido y verificado**. Gravedad: media. El LCP WOL incluido
no lleva firma; se conserva el bloqueo de seguridad y la GUI explica el requisito.
Un LCP firmado permite autorizar al editor seleccionando el paquete original.
Evidencia: captura aportada por el usuario del diálogo «Activar Wake-on-LAN».
La versión instalada y la procedencia/firma del LCP no se pueden determinar
a partir de la captura.

Secuencia a reproducir: abrir la activación de Wake-on-LAN, marcar
`network.udp`, `functions.register`, `ui-action.register` y «Autorizar ejecución
trusted (requiere editor autorizado)», y pulsar «Activar plugin».

Mensaje mostrado, con su identificador tal como aparece en la captura:

```text
el runtime trusted requiere un LCP firmado por un editor confiable; usa plugin publisher trust (0e94E1E397)
```

Impacto observado: la activación queda bloqueada y el diálogo remite a un comando
CLI sin completar el flujo de autorización del editor desde esa pantalla.
Referencia para investigar: `PluginManager.enable()` en
`src/lanctl/core/plugins/manager.py`, verificación de firma y almacén de editores
confiables. Se confirmó el bloqueo para paquetes sin firma y para editores no autorizados.
La GUI distingue ambos casos; no se concede confianza al marcar permisos.

Criterio de aceptación: un paquete firmado por un editor autorizado se activa con
los permisos concedidos; si falta esa confianza o la firma no es válida, la GUI
explica el requisito concreto y los pasos necesarios. La corrección debe conservar
la validación de firmas y añadir regresiones para ambos casos.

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
  **CLI, TUI o GUI como interfaz preferida al iniciar LANCTL sin argumentos**.
  Debe aplicarse tanto al doble clic sobre el ejecutable principal como a su
  invocación desde una terminal. Los argumentos explícitos deben conservar su
  prioridad sobre esta preferencia. Verificar los tres modos en ambos arranques.
- [x] **P13.** Permitir configurar el comportamiento de la GUI principal al abrir un
  launcher: **cerrar la GUI de LANCTL** o **mantenerla abierta**. Comprobar que
  cerrar la ventana principal no cierre el launcher y que un fallo al abrirlo
  mantenga visible el error, sin cerrar prematuramente LANCTL.
- [x] **P14.** Impedir que se abran dos ventanas GUI del mismo launcher. Detectar la
  ventana existente, restaurarla si está minimizada y traerla al frente al
  solicitar otra apertura. Revisar este comportamiento desde LANCTL, terminal
  y doble clic, incluyendo aperturas simultáneas y recuperación después de un
  cierre inesperado, para evitar duplicados o bloqueos por instancias obsoletas.
- [x] **P15.** Verificar que **launchers distintos puedan permanecer abiertos al mismo
  tiempo** y mantengan comunicación y feedback entre ellos: estado de apertura,
  cierre y errores, eventos y actualización de los datos compartidos que les
  correspondan. Confirmar que cada interfaz refleje los cambios relevantes sin
  reiniciarse, respete el contexto de su proyecto y que cerrar un launcher no
  interrumpa los demás. Incluir la GUI de LANCTL cuando se configure para seguir
  abierta y probar la coordinación cuando se cierre.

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

### GUI: disposición y recorte de la barra inferior

Estado: **corrección validada en navegador** el 15/10/2026. Se conserva la
corrección de interfaz que el usuario indicó en curso el 14/10/2026: pruebas con
50 proyectos/plugins, desplazamiento y ventanas de 790×570, 660×460 y 375×650.

Evidencia: dos capturas de la vista de proyectos; la primera muestra la barra
inferior con plugins, CLI, Actividad y Sistema, y en la segunda esa barra no
queda visible dentro de la ventana. La primera captura muestra la versión 0.3.3.

- [x] **P28.** Validar la corrección que ya está en marcha: la barra y sus controles
  deben permanecer visibles y accesibles al redimensionar la ventana y desplazar
  la lista de proyectos, sin recortes ni superposiciones.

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

P32 permanece abierto: instalación/actualización/desinstalación en Windows
limpio, Linux ARM64 y acceso SSH desde otra máquina. Las pruebas locales y los
smokes de GUI no sustituyen esas comprobaciones. La matriz registra el alcance
exacto de cada prueba y los hallazgos corregidos.

## Próxima revisión: pendientes añadidos el 16/10/2026

Estado actualizado el **16/10/2026**. Los avances de GUI-DESIGN y AUDITOR se
indican por separado; las comprobaciones de backend se amplían en
[la matriz de verificación](BACKLOG-VERIFICATION.md).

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
- [x] **P35.** Revisar el feedback del sistema de temas y paletas de colores:
  comprobar cómo se reflejan los cambios seleccionados en la interfaz y en los
  ajustes guardados. Definir y añadir opciones básicas de configuración de la
  GUI; las opciones concretas quedan por determinar en esa revisión.
- [x] **P36.** Al crear un proyecto, rellenar automáticamente el campo de carpeta
  de guardado con la ruta predeterminada. Permitir que el usuario la edite o
  seleccione otra carpeta si lo desea, sin exigir una selección manual para
  aceptar la ubicación predeterminada.

## Observaciones de GUI del 16/10/2026

- [x] **P37.** Ajustar Inicio al área útil inicial, incluyendo escalado de Windows,
  para mostrar los cinco launchers completos sin scroll. Mantener cabecera y pie
  visibles al redimensionar.
- [x] **P38.** Completar Configuración GUI con las opciones de programa y proyecto
  agrupadas por temas, reutilizando el catálogo y las validaciones compartidas
  del CLI. Diferenciar campos editables y automáticos y comprobar persistencia.
- [x] **P39.** Hacer que la terminal integrada ocupe el espacio disponible al
  redimensionar; solo la salida debe desplazarse, con entrada y pie visibles.
- [ ] **P40 · Validación especial · Pendiente de firma autorizada.** Revisar con AUDITOR el diálogo de permisos de plugins y el bloqueo
  por firma no válida (mDNS + SSDP Discovery). Distinguir permisos, firma y
  confianza del editor; relacionado con P34/P05. No asumir fallo del backend
  ni retirar validaciones de seguridad. Anotación enviada a AUDITOR.
  **Parcial — AUDITOR:** confirmado que los LCP incluidos de mDNS/SSDP y WOL
  carecen de firma; el bloqueo es correcto. Corregidos fallos independientes del
  backend de validación, estado y persistencia, con regresiones. Sigue pendiente
  distribuir LCP firmados por el editor del proyecto y verificar su instalación
  real. P42 conserva la evidencia del mismo caso; no es una incidencia adicional.
- [x] **P41.** Ampliar P36: proponer valores iniciales editables para metadatos
  técnicos de proyectos, especialmente LAN, sin copiar datos privados del
  proyecto anterior ni sobrescribir VLF existentes.

La confirmación de cambios sin guardar de LANCTL utiliza ahora un diálogo
propio con botón principal verde lima, en lugar del aviso «Esta página dice».
- [ ] **P42 · Validación especial · Seguimiento de P40.** Seguimiento de P40: revisar permisos y firmas de plugins a partir del
  bloqueo reportado al activar **LANCTL mDNS + SSDP Discovery**. Relacionado con
  P34 y con el antecedente de Wake-on-LAN de P05.

  Evidencia reportada: captura del 16/10/2026 del diálogo «Activar LANCTL mDNS +
  SSDP Discovery», que muestra los permisos `scanner.register`,
  `functions.register` y `network.scan`. El diálogo informa de que el paquete
  no tiene una firma válida, solicita un LCP firmado y no permite activarlo.
  La captura por sí sola no demuestra un fallo del backend: el bloqueo de este
  paquete sin firma es correcto. La auditoría posterior encontró y corrigió
  otros fallos de integridad, activación y persistencia, registrados en la matriz.

  Revisión técnica realizada: permisos solicitados/concedidos, autorización
  del runtime `trusted`, validez de la firma y confianza del editor. La firma de
  los cuatro plugins `trusted` del catálogo sigue pendiente de distribución;
  no se ha generado ni autorizado una identidad oficial durante la auditoría.


Implementación GUI del 16/10/2026: P36/P37/P38/P39/P41 completados con
validación local de catálogo compartido, persistencia y distribución a tamaños
790×570, 960×590, 660×460 y 1440×900. P40/P42: el flujo gráfico ahora permite
instalar una versión firmada verificada sin recurrir a comandos; la auditoría
de la distribución/firma de los paquetes sigue separada. No se autoriza un
paquete sin firma por marcar sus permisos.

## Errores reportados en el chat — 16/10/2026

- [x] **P43.** Corregir la excepción no controlada al inicializar un icono
  mediante `System.Drawing.Icon.Initialize(Int32 width, Int32 height)`.
  **Corregido y verificado localmente — AUDITOR, 16/10/2026. Gravedad alta:**
  LANCTL y LANIP pasaban un PNG a `webview.start(icon=...)`; el backend WinForms
  lo entregaba directamente a `System.Drawing.Icon`, que exige un ICO. Los dos
  PNG reproducen exactamente la excepción reportada. Se selecciona ahora el
  ICO incluido en Windows y se conserva el PNG en las otras plataformas.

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

  Durante la revisión, el adaptador nuevo `suite/launcher_gui.py` de GUI-DESIGN
  introdujo la misma llamada con PNG. Corregidos únicamente su importación y
  selección de icono. Ocho regresiones adicionales reproducen la excepción y
  pasan después para LANWIRE/LANRACK/LANACCESS/LANMON: **24 regresiones de P43
  aprobadas** en el árbol compartido. Sus nuevas interfaces siguen bajo
  GUI-DESIGN y no forman parte de los ejecutables aislados de esta revisión.

  Los artefactos de prueba están en `dist/p43-verified/`, incluido
  `LANCTL-0.3.3-p43-setup.exe`. Se han separado del desarrollo concurrente de
  GUI-DESIGN; no se ha actualizado la instalación del usuario. La prueba de
  arranque empaquetado de LANIP requiere un registro de plugins válido por P44.
  Detalle y límites en `docs/BACKLOG-VERIFICATION.md`.

- [x] **P44.** Corregir la inicialización del registro de plugins y migrar el vacío histórico.
  **Completada y verificada en fuentes — 16/10/2026. Gravedad alta.** Detectado al verificar P43:
  `ensure_data_layout()` creaba `plugins/registry.json` con `{}`, pero
  `PluginManager._read_registry()` exige `schemaVersion: 1` y un objeto `plugins`.
  La GUI de LANIP muestra «registro de plugins no válido»; el ejecutable puede
  terminar con código 2 antes de abrirla. Es independiente del formato del icono.
  GUI-DESIGN corrigió la plantilla de creación a `{"schemaVersion": 1, "plugins": {}}`.
  AUDITOR comprobó con datos temporales nuevos que ese documento se crea y
  `PluginManager` inicia correctamente. La validación de permisos y firmas no
  se ha relajado. El instalador aislado de P43 es anterior a este ajuste.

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

- [x] **P45.** Añadir una selección de cinco temas durante la instalación, con
  nombre y vista previa. Guardar la elección mediante la configuración compartida
  del programa y conservar el tema existente en actualizaciones, salvo cambio
  explícito del usuario.
  **Reabierta por reporte visual — 17/10/2026.** En el instalador
  «LANCTL GUI experimental (NO ESTABLE) version 0.3.4-alpha.1», página
  «Apariencia inicial», no se ven las imágenes de ejemplo de los temas.
  La captura aportada muestra las cinco opciones y «Bosque» seleccionado,
  pero el área de vista previa aparece vacía, con el texto «LANCTL · Vista
  previa de fondo y acento» apenas legible. Resultado esperado: mostrar una
  imagen representativa del aspecto del programa y actualizarla al cambiar
  de tema. Pendiente de diagnóstico: comprobar generación, inclusión y carga
  de los recursos en el instalador compilado, así como contraste y renderizado
  del control. Validar visualmente las cinco opciones en el Setup distribuido;
  la implementación en fuentes no cierra este fallo observado en el instalador.
  **Corregida y comprobada — 17/10/2026.** El instalador usa cinco capturas
  reales del GUI con las paletas del Core, incluidas y extraídas como BMP,
  en lugar de paneles de color. Pasan 16 pruebas de recursos/distribución.
  El usuario abrió el Setup actualizado y confirmó que las cinco imágenes
  son distintas y se ven completas: «Sí, las cinco se ven bien». La captura
  automatizada de la ventana elevada no estuvo disponible; la evidencia visual
  corresponde a esa comprobación humana. Se conserva el contrato de preferencias.
- [x] **P46.** Permitir elegir si se instalan los plugins predeterminados del
  programa, con selección individual opcional. Adaptar el empaquetado y el primer
  inicio para respetar la elección, distinguir los recursos necesarios (como el
  tema base) de los plugins opcionales y conservar permisos, firmas y confianza
  del editor. Mantener las elecciones existentes al actualizar.
- [ ] **P47.** Ofrecer al finalizar la instalación las opciones «Abrir LANIP» y
  «Realizar un primer escaneo». Arrancar la GUI con el usuario normal, mostrar la
  red detectada y permitir seleccionar interfaz/rango cuando haya varias redes;
  mostrar el progreso del escaneo en la GUI y ejecutarlo solo si se ha elegido.
  **Implementado y probado:** selector con máscara real, origen ICMP/ARP,
  progreso y reintento conservando la petición tras fallo. Queda completar
  REF-P47-interface y verificar varias NIC reales.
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
  inventario desde la GUI de LANIP. Reutilizar el seguimiento incremental del
  log común, con actualización automática, colores por nivel, filtros, pausa
  y navegación del historial; conservar el origen de los eventos y limitar el
  uso de memoria. Añadir un botón en la GUI de LANIP para abrir este visor en
  otra terminal, tanto desde fuentes como desde los ejecutables instalados y
  portables. Cerrar el visor no debe cerrar LANIP ni interrumpir sus tareas.
  Distinguir el log operativo de las auditorías VLF y explicitar su cobertura;
  verificar que las operaciones registradas desde la GUI aparecen en directo.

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
  de información de las GUI un botón de texto «Report a bug», con el mismo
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
  información de la GUI de LANCTL mostrada por el usuario. Trasladar el visor
  «Actividad» de esa barra al launcher LANMON, conservando el acceso a los
  mensajes de actividad de LANCTL. Actualmente son mensajes locales en memoria
  de la GUI (hasta 100), distintos del historial compartido y de los eventos de
  monitorización que ya muestra LANMON: definir su transporte y conservación
  para que el traslado no pierda información ni mezcle sus orígenes.
  Coordinar el visor con P49. Revisar el impacto en las interfaces CLI/TUI y
  conservar sus comandos, consultas de logs e historial y contratos públicos;
  retirar el reloj visual no elimina las marcas de tiempo de los registros.
  Verificar actividad entre procesos, selección de proyecto/sesión y cierre de
  ventanas, además de las regresiones relacionadas de GUI, CLI y TUI.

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
  entre GUI y CLI/TUI, verificar el comportamiento desde los ejecutables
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

Ámbito implementado: `gui/wire-gui.js`, `gui/physical-gui.js`,
`gui/launcher.css` y pruebas de interacción de LANWIRE/LANRACK. Mantener la estética actual y los datos y contratos del inventario.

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
  y visibles como datos en **LANWIRE**, con representación coherente en **GUI y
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


## Frentes de equipos en LANRACK — 17/10/2026

- [x] **P66.** Superponer skins vectoriales genéricas en la elevación del rack:
  switches rackmount y de sobremesa, combinaciones RJ45/SFP, paneles,
  servidores, SAI, routers, bandejas y paneles ciegos. Catálogo de 30 plantillas
  y frente personalizado con vista previa, altura, montaje y conectores.
  Guardar apariencia versionada sin inventar puertos ni alterar conexiones;
  validar ocupación de varias U, traslados desde LANWIRE y límites del rack.
  Mantener vista simple, tamaño ajustable y estética grafito/lima.
  Implementado en fuentes; comprobaciones en `docs/BACKLOG-VERIFICATION.md`.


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

P67/P68 validadas e incorporadas a las fuentes de la rama de trabajo: Python
3.10, reglas y umbral conservados; 483 archivos con formato correcto. Las dos
suites de Coverage pasan 1.208 pruebas y 645 subpruebas cada una, con un caso
POSIX omitido en Windows y 21 pruebas GUI heredadas excluidas por la política
existente. Ambas miden 69,3568 %: mismos contadores de líneas y ramas. Las PR
remotas permanecen sin fusionar y la integración en `main` sigue su revisión.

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

- [x] **P69 · Completada en fuentes — 22/10/2026.** Corregir los cruces de configuración entre GUI, TUI y CLI:
  **Dependencia actualizada 22/10: REF-P69-settings y REF-P69-remote-lifecycle
  están completadas y verificadas en fuentes. Separación por interfaz y launcher
  implementada y verificada; los recursos visuales de GUI-DESIGN no se modifican.**
  cada interfaz solo podrá consultar y modificar sus preferencias específicas
  y los ajustes comunes del programa o proyecto. Definir en un catálogo
  compartido una lista explícita de ajustes editables, con ámbito de interfaz,
  launcher, programa/proyecto, validación y permisos administrativos cuando
  correspondan. No exponer variables internas, rutas de bases y locks,
  esquemas, identificadores, estado de ejecución ni secretos como ajustes.
  Usar `docs/CONFIGURATION-USER-REVIEW.txt` como referencia de revisión,
  contrastándolo con los consumidores y servicios actuales antes de implementar.
  Filtrar tanto los catálogos y menús como las operaciones de guardado en el
  backend: rechazar claves ajenas a la interfaz, internas o desconocidas aunque
  se invoque directamente el adaptador, sin cambios parciales. No confiar
  únicamente en controles ocultos ni en el nombre del launcher; el contexto
  de interfaz debe determinarlo el adaptador de entrada, no un valor arbitrario
  enviado por el cliente. Aplicar el criterio a los editores generales y por
  launcher, formularios específicos y rutas compatibles de configuración.
  Separar, por ejemplo, `startup.closeGuiOnLaunch` (GUI), las preferencias
  `tui.*` (TUI), el comportamiento CLI y `ip.listColumns` (CLI/TUI), conservando
  los ajustes funcionales comunes. Un CLI integrado conserva su contexto CLI.
  Mantener las preferencias existentes al ocultarlas de interfaces ajenas y
  conservar los servicios compartidos de validación, transacciones y permisos.
  Verificar la matriz de lectura/escritura GUI/TUI/CLI, los ajustes comunes,
  accesos directos al backend, permisos administrativos y ausencia de variables
  internas; actualizar ayuda y referencias si cambia el contrato de comandos.

  **Cierre:** lista explícita compartida; GUI/TUI/CLI y editores por launcher
  filtran lectura y rechazan escrituras ajenas sin cambios parciales. Proyecto
  compartido y valores ocultos conservados. LANWIRE TUI mantiene su archivo y
  valida claves/tipos antes de escribir. Las opciones locales explícitas
  `--tui-*`/`--close-gui-on-launch` conservan su contrato; no conceden excepciones
  al catálogo, formularios o sesiones remotas. Se impide también la autorización
  implícita de solicitudes remotas sin cambio de valor. **56 regresiones nuevas**;
  integral de **1.691 pruebas y 1.008 subpruebas**, una omisión POSIX, cero fallos;
  cobertura **72,4941 %**. Permisos, 1.243 firmas previas y configuración local
  conservados. Ayuda, referencias y catálogo actualizados. P71 puede reutilizar
  esta política; no se certifica todavía distribución nativa ni CI remoto.

## Explicación del servicio LANMON en el instalador — 17/10/2026

- [ ] **P70.** Sustituir el texto «Monitor service» por **«Servicio de
  monitorización en segundo plano (LANMON)»** en la selección de componentes
  del instalador. Añadir una explicación visible en esa pantalla: instala
  LANMON como servicio de Windows para ejecutar las comprobaciones de
  monitorización configuradas en segundo plano, sin mantener abierta la GUI
  ni una terminal. Aclarar que es opcional y que desmarcarlo no elimina LANMON
  ni impide utilizarlo de forma interactiva. Incluir el servicio LANMON entre
  los componentes marcados por defecto al seleccionar el tipo de instalación
  **Standard**, manteniendo la posibilidad de desmarcarlo en la selección
  personalizada. Actualmente el componente `monitor` solo declara los tipos
  `monitor custom`; corregir su pertenencia para incluir también `standard`
  y comprobar la selección inicial y los cambios del desplegable de tipos.
  Comprobar que el nombre completo
  y la explicación sean legibles sin recortes en el instalador; describir
  fielmente el comportamiento real del servicio. El cambio de selección
  predeterminada no modifica el funcionamiento del motor de monitorización.

  **Avance 21/10:** texto, explicación con altura calculada y selección Standard
  implementados; regresión de componentes correcta e Inno compila el Setup.
  Sigue pendiente revisar visualmente el recorrido nativo y cambios de tipo.

## Asistente de instalación por pasos — 17/10/2026

- [ ] **P71.** Reorganizar las opciones del instalador en cinco páginas de
  configuración, respetando este orden y coordinando P45–P47 y P70. Son pasos
  de opciones dentro del asistente; conservar las pantallas necesarias de
  destino, progreso y finalización sin repetir selecciones.

  1. **Integración y segundo plano:** casillas para añadir LANCTL al PATH y
     «Servicio de monitorización en segundo plano (LANMON)». Explicación breve
     del PATH y más detallada del servicio, su funcionamiento sin ventanas y
     su carácter opcional. Mantener LANMON seleccionado en Standard según P70.
  2. **Plugins incluidos:** selección individual de los complementos distribuidos
     por el autor de LANCTL, con selección de todos o ninguno y descripción
     breve. Instalar un plugin no debe omitir comprobaciones de firma, confianza
     ni permisos; reutilizar P46 sin volver a marcarlo como no implementado.
  3. **Tema general GUI:** elegir uno de los cinco temas de P45, con nombre y
     vista previa. Aplicar la selección a la estética general de todas las
     ventanas GUI de la suite mediante el contrato compartido, preservándola
     al actualizar. No trasladar preferencias visuales GUI a CLI/TUI.
  4. **Acceso remoto, solo en instalación avanzada:** permitir activar SSH y/o
     WEB-GUI y crear el usuario inicial y sus credenciales de acceso, con
     confirmación de contraseña y validación mediante servicios de LANACCESS.
     Mantener estos accesos desactivados salvo elección explícita. Permitir
     gestionar después varios usuarios con credenciales propias, no una única
     contraseña compartida. No guardar secretos en logs, argumentos de proceso
     ni respuestas persistentes del instalador; conservar usuarios existentes
     durante actualizaciones. No confundir estas cuentas con credenciales de
     dispositivos del inventario. Omitir la página en el recorrido normal.
  5. **Accesos directos:** cuadrícula con filas LANCTL, LANIP, LANWIRE, LANRACK,
     LANACCESS y LANMON, y columnas Escritorio y Barra de tareas de Windows.
     Selección independiente por aplicación y destino. Verificar los mecanismos
     oficiales de anclaje y su disponibilidad en las versiones de Windows
     admitidas; cuando requieran intervención del usuario, solicitar el anclaje
     o proporcionar la acción guiada, sin prometer un anclaje automático ni
     mostrar éxito si Windows no lo ha confirmado. Mantener separadas barra
     de tareas y menú Inicio.

  Al finalizar, conservar las opciones de abrir LANIP y realizar el primer
  escaneo de P47. Verificar avanzar/retroceder sin perder elecciones, recorrido
  estándar y avanzado, actualización conservando preferencias y correspondencia
  entre lo elegido y lo realmente instalado/configurado. Esta entrada define
  el flujo pendiente; no supone que las nuevas páginas estén implementadas.

  **Avance P71.4:** implementada la creación opcional de la primera cuenta
  administrativa del servicio mediante `lanaccess remote-setup`, ofrecida por
  Setup después de aplicar ACL. Formulario con confirmación, autenticación
  Scrypt existente, bloqueo entre procesos, rechazo de rutas incompatibles y
  conservación de cuentas al actualizar. Probada la integración navegador/API
  real en un almacén temporal. No activa listeners ni firewall y no completa
  las cinco páginas de P71. Falta la comprobación humana del recorrido elevado
  del instalador definitivo; la instalación silenciosa lo omite.
  **Corrección Linux (04/11):** QProcess separa stdout/stderr. La respuesta JSON
  de creación de cuenta ya no se contamina con diagnósticos de autenticación/Qt;
  stderr del helper no se registra ni se interpreta como éxito. Regresión Qt
  con proceso real y almacén de cuenta temporal; sin elevar ni instalar paquetes.
  No se atribuye a esta causa el fallo del portátil sin reproducir su instalable.
  **Recorrido Linux (04/11):** selección explícita de instalación avanzada;
  cuenta remota y su página omitidas del recorrido normal. Volver al modo normal
  invalida esa selección efectiva y limpia contraseñas, conservando otras opciones.
  Recursos bilingües del asistente extraídos a setup_messages.py. 26 pruebas
  Linux/idiomas correctas; cinco páginas Windows y certificación siguen pendientes.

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

- [ ] **P88 · Alta · En curso.** Centralizar el cambio de proyecto de las GUI
  exclusivamente en la GUI principal de LANCTL y actualizar todos los launchers
  abiertos. **Criterio revisado por el usuario — 18/10/2026:** retirar los
  selectores y acciones de cambio de proyecto de las GUI de los launchers;
  sustituye la propuesta anterior de cambiar desde LANWIRE o cualquier selector.
  Mostrar el nombre del proyecto de trabajo en la barra inferior de LANIP,
  LANWIRE, LANRACK, LANACCESS y LANMON, como información sin selector. Coordinar
  el acceso a LANCTL con P75. Verificar que el nombre corresponde al contexto
  real de los datos y se actualiza al completar el cambio, sin anunciar un
  proyecto nuevo mientras se muestran datos del anterior. Esta restricción
  corresponde a las GUI y no retira contratos públicos CLI/TUI. Causa confirmada:
  `Session` fijaba la selección inicial y los servicios GUI mantenían rutas antiguas.
  Plan: reconciliar la configuración compartida en `core/session.py`, conservar
  una instantánea por operación en Core, renovar los servicios GUI y refrescar
  selector/inventario juntos. Rechazar formularios de otro proyecto sin perder
  sus datos y conservar las operaciones ya iniciadas en su workspace original.
  Archivos: Core de configuración/sesiones, adaptadores Suite/Launcher/LANIP,
  integración RPC en JS y pruebas de coordinación/GUI/TUI. Dependencias:
  coordinador y workspaces existentes; no depende del rediseño GUI-DESIGN.
  Riesgo alto: escrituras cruzadas, escaneos concurrentes y preferencias guardadas
  desde instantáneas antiguas. Verificar procesos reales, cambios sin guardar,
  APIs existentes y suite completa antes de cerrar.
  Se identifica como P88 para evitar reutilizar P74, que corresponde a la
  clasificación de elementos interiores, de entorno e independientes de racks.
  **Subestado técnico — 18/10/2026:** sincronización Core/adaptadores corregida
  en fuentes: selección compartida, renovación de servicios, protección de
  formularios antiguos y preferencias, y contexto estable para operaciones ya
  iniciadas. Conserva firmas públicas e IDs; detalle de pruebas en
  `BACKLOG-VERIFICATION.md`. El inventario físico sigue en su almacén compartido
  existente, sin migrarlo ni incorporarlo ficticiamente al VLF.
  **Actualización — 18/10/2026:** selección gráfica centralizada en LANCTL y
  nombre informativo en el pie de los cinco launchers, con sus accesos LANCTL.
  Pruebas de navegador con las seis ventanas y servicios reales. Los arranques
  de LANRACK, LANWIRE y LANACCESS ya no convierten rutas predeterminadas en
  overrides fijos: siguen los almacenes del proyecto; los argumentos explícitos
  siguen teniendo prioridad. Las APIs y los comandos anteriores se conservan.
  **Pendiente de entrega de P88:** reconstruir instalables y repetir la
  validación de las ventanas compiladas. No se considera publicado por estar
  corregido únicamente en las fuentes.

## Inicio gráfico sin consola adicional — 17/10/2026

- [ ] **P73.** Corregir el arranque de las GUI de LANCTL y sus launchers desde
  los accesos directos para que no aparezca una terminal adicional del backend,
  ni permanezca visible ni parpadee durante el inicio. Revisar el empaquetado
  Windows y los destinos de los accesos del menú Inicio, escritorio y barra
  de tareas, coordinándolo con P71. Conservar el funcionamiento de CLI/TUI,
  entrada/salida estándar, redirecciones y códigos de salida; no desactivar
  indiscriminadamente la consola de todos los ejecutables. Tampoco ocultar o
  cerrar una terminal existente del usuario al invocar un modo gráfico desde
  ella. Mantener el registro de errores y logs compartidos y su consulta en
  LANMON, incluidos los fallos de arranque gráfico; ofrecer información útil
  si la GUI no llega a abrirse. Verificar los seis launchers en instalación
  y portable, apertura desde accesos y desde terminal, lanzamiento de otras
  GUI desde LANCTL y apertura explícita de CLI/TUI y LANMON desde la GUI.

  **Avance 21/10:** host `lanctl-window.exe` con subsistema Windows GUI y lista
  cerrada de launchers, accesos GUI de Setup y apertura entre GUI actualizados.
  Los seis ejecutables de consola conservan su contrato. 47 pruebas de rutas,
  errores, distribución y suite GUI pasan. Host compilado: subsistema PE 2;
  LANCTL de consola conserva PE 3. Pendiente certificación nativa instalada y
  portable; el build de comprobación no es una entrega estable.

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
  coherentemente en LANRACK y LANWIRE, GUI y TUI: interiores en la elevación,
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
  información de las GUI de LANIP, LANWIRE, LANRACK, LANACCESS y LANMON, con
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
  a las barras GUI; no introduce preferencias gráficas en CLI/TUI (P69).

## Colocación y bandejas en LANRACK — 18/10/2026

- [x] **P76 · Implementado en fuentes y verificado.** Permitir seleccionar un elemento en LANRACK y moverlo a otra
  posición U del armario mediante una acción explícita de reubicación. Mostrar
  la posición actual y los destinos disponibles y validar el movimiento antes
  de persistirlo, sin cambiar identidad, puertos ni conexiones. Gestionar las
  posiciones desde LANRACK y reflejarlas en LANWIRE, GUI y TUI; coordinar con
  P66 y P74 y utilizar servicios compartidos y actualización transaccional.

- [x] **P77 · Implementado en fuentes y verificado.** Completar la edición y representación de elementos que ocupan
  varias unidades U consecutivas. Conservar y unificar el cálculo de altura
  ocupada ya existente, evitando un segundo campo o cálculo incompatible.
  Permitir indicar la altura del elemento además de su unidad de inicio;
  representar toda su extensión y reservar esas posiciones. Rechazar alturas
  no enteras o menores que 1, solapamientos y colocaciones que excedan la
  altura del armario (4–52 U), tanto al crear como al mover o redimensionar.
  Verificar elementos de 1 U y varias U, límites y cambios concurrentes.

- [x] **P78 · Implementado en fuentes y verificado.** Incorporar las **bandejas** como elementos físicos identificables
  y editables en LANRACK, con posición y altura en U configurables, capaces
  de contener varios dispositivos pequeños; caso de referencia: **OTG y router
  neutro en una misma bandeja**. Reutilizar o evolucionar las representaciones
  `tray` existentes en lugar de crear tipos visuales incompatibles. Definir
  una relación explícita entre bandeja y dispositivos alojados: la bandeja
  reserva las U en el armario y sus dispositivos no vuelven a ocupar esas U
  como montajes independientes. Conservar los dispositivos como registros
  propios con sus puertos y enlaces, mostrar su pertenencia a la bandeja y
  permitir incorporarlos o retirarlos. Mover la bandeja debe trasladar su
  contenido de forma coherente; impedir ciclos de contención y no borrar sus
  dispositivos al retirar la bandeja: resolver explícitamente su reubicación.
  Coordinar `rack`, `in_rack` y `unit` con P74 y definir el esquema versionado
  y la migración antes de persistir la relación, sin inventar posiciones de
  montajes directos para los dispositivos alojados. Representar bandeja y
  contenido en LANRACK y LANWIRE, GUI/TUI, conservando todas sus conexiones.
  Verificar bandejas vacías y con varios equipos, cambio de tamaño, movimiento,
  retirada de contenido y guardado/reapertura. Depende del modelo de ocupación
  y movimiento de P76/P77; estas tareas amplían las capacidades existentes
  y se han implementado como relaciones de inventario, además de la skin.
  La conversión explícita de bandejas de `layout` conserva la descripción
  heredada y retira el dibujo duplicado en la misma transacción. Las bandejas
  montadas ofrecen «Alojar dispositivo»; su retirada requiere reubicación.

## Error al finalizar un escaneo de red — 18/10/2026

- [x] **P79 · Corregido en fuentes.** Investigar el error mostrado en la GUI al terminar de escanear
  una red. Reporte del usuario, pendiente de reproducción y diagnóstico:

  ```text
  'idf'
  Origen: LANCTL.GUI.Desktop.Response
  Código: GUI.DESKTOP.FAILED
  ID: 0e4FDE31E6
  ```

  No se ha aportado versión, traza completa ni confirmación de si los resultados
  del escaneo se conservaron. Correlacionar el ID con los registros y localizar
  el origen real antes de atribuir una causa al mensaje `'idf'`. Revisar la
  finalización del escaneo y la actualización de resultados en la GUI. Criterio
  de cierre: reproducir el caso, corregir su causa y verificar que el escaneo
  finaliza y muestra sus resultados sin este error, con regresión del caso
  identificado. Si se modifican puntos de error, regenerar y comprobar
  `errorList.txt` mediante `tools/generate_error_catalog.py`.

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

  Origen: LANCTL.GUI.Desktop.Response
  Código: GUI.DESKTOP.FAILED
  ID: 0e4FDE31E6
  ```

  **Ampliación del reporte:** al intentar cerrar LANIP eligiendo guardar los
  cambios también aparece un error. En este caso el usuario aporta únicamente:

  ```text
  Origen: LANCTL.GUI.Desktop.Response
  Código: GUI.DESKTOP.FAILED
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
  ese alcance. La GUI resuelve el cierre; el envoltorio CLI no repite el
  guardado, evitando guardar otro proyecto seleccionado justo después desde
  otra sesión. Se comprueban las dos decisiones con esa carrera real simulada.
  Pasan nueve combinaciones guardar/descartar/cancelar y sesiones compartidas,
  además de fallo de guardado sin cierre y la prueba de diálogo en navegador.
  El caso de guardar tras editar IDF queda cubierto por la regresión P79;
  no se atribuyen a esa causa errores distintos sin su diagnóstico.

## Simplificación de LANRACK y edición desde las vistas — 18/10/2026

- [x] **P81 · Completado en fuentes — 20/10/2026.** Simplificar la GUI de
  LANRACK según la revisión del usuario.
  Eliminar el deslizador que ajusta el tamaño visual de las unidades: la escala
  de la interfaz debe adaptarse automáticamente al redimensionar la ventana,
  sin cambiar las dimensiones físicas ni la altura U de los equipos o racks.
  Reducir al mínimo el cuadro de datos y colocar «Volver a la sala» y
  «Ver unidades simples» como botones sencillos en la parte superior.
  Conservar las acciones «Actualizar», «Nuevo CPD» y «Nuevo rack». Retirar de
  esta vista el botón «Abrir LANWIRE»; coordinar la navegación general con P75.
  Esta petición sustituye el ajuste manual de tamaño visual contemplado en
  la tarea de frentes de equipos P66. Comprobar distintas dimensiones de ventana,
  legibilidad y acceso a todos los controles y unidades, sin solapamientos.
  **Verificado:** cabecera compacta fija al desplazar, escala automática con
  mínimo legible, vistas simple/frentes y equipos multi-U; edición y datos
  conservados. Suite completa: 1.317 pruebas, 645 subpruebas, una omisión POSIX
  en Windows; cobertura combinada 70,5093 %. Falta entregar un nuevo compilado.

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

- [x] **P84 · Implementado y verificado en fuentes.** Ampliar y organizar las opciones generales de LANWIRE para
  crear elementos desde su propia interfaz. Incluir una acción visible para
  crear cables o enlaces («wire») y revisar qué otros tipos de elementos
  gestionables carecen de acción de alta, exponiendo las operaciones compatibles
  con el modelo existente. Tomar como referencia la disponibilidad de acciones
  de creación de LANRACK, como «Nuevo rack», y mejorar la interfaz para ofrecer
  explícitamente «Nuevo CPD» («new CPD» en el reporte). Coordinar esta última
  acción entre LANWIRE y LANRACK con P81, manteniendo nombres y comportamiento
  coherentes. Permitir crear y editar sin abrir otro launcher, según P82;
  reutilizar el inventario y servicios compartidos, sus validaciones y permisos.
  Crear en el proyecto activo sin introducir selectores de proyecto en los
  launchers (P88). Verificar altas desde un proyecto vacío y con datos,
  validación de extremos y puertos para los cables/enlaces, cancelación,
  actualización de vistas y conservación tras guardar y reabrir el proyecto.
  **Cierre 21/10:** resuelta REF-P84. Acciones Nuevo cable/rack/CPD, edición
  y asignación de CPD, extremos opcionales validados atómicamente y selección
  del elemento creado. 28 pruebas de creación/launchers pasan, incluida GUI
  real en Edge sin ventanas nativas y reapertura en una instalación vacía.
  Los tres fallos conocidos anteriores son ahora regresiones normales que pasan.

- [x] **REF-P84 — Alta: aislamiento y persistencia del inventario físico.**
  Implementado en fuentes el 21/10/2026: base por proyecto, entrada VLF física
  versionada, cambios pendientes, guardado/verificación y migración explícita
  sin borrar la base global. Pasan las tres regresiones originales y 11 casos
  adicionales; desbloquea P84. Ampliado con rechazo de recreación silenciosa de
  bases físicas desaparecidas y guardado automático de cambios desde GUI.
  Decisión humana confirmada: conservar la base antigua e importar explícitamente.
  Se conserva debajo el diagnóstico que originó la tarea:
  Prioridad anterior a P84/P85. Al cambiar First → Second, racks, cables y CPD
  siguen apareciendo desde la base física global. Los cambios físicos no
  marcan el proyecto como pendiente y guardar el VLF no permite recuperarlos
  en una instalación limpia. No equivale a pérdida del archivo global original,
  que permanece en disco, pero sí impide transportar y restaurar esos datos
  con el proyecto y puede provocar modificaciones sobre la red equivocada.
  Revisar `core/projects/workspace.py`, `save_policy.py`, `fingerprint.py`,
  `vlf.py`, configuración/rutas y los adaptadores IDF y LANWIRE/LANRACK.
  Requiere formato físico versionado compatible, aislamiento por proyecto,
  detección de cambios, guardado/verificación/reapertura y una transición
  explícita del inventario global histórico sin asignarlo arbitrariamente
  a un proyecto. Conservar IDs, relaciones, CPD, puertos, frentes y ubicaciones.
  Riesgo de implementación **Alto**; impacto transversal en CLI/TUI/GUI y
  recuperación de proyectos. Plan detallado y tres reproducciones:
  `BACKLOG-VERIFICATION.md`, sección REF-P84.

## Doble clic sin datos del elemento en LANWIRE — 18/10/2026

- [ ] **P85 · Fuentes verificadas; pendiente distribución nativa.** Corregir la acción predeterminada del doble clic sobre un
  elemento de LANWIRE para mostrar directamente sus datos y permitir editarlos
  según P82. En la captura del usuario, el elemento «OTG de compañía» abre
  el diálogo «Acciones · OTG de compañía», que solo muestra botones como
  «Ver y editar datos», «Centrar» y opciones de conexiones/ramas, sin presentar
  los datos del elemento. Evitar ese paso intermedio para consultar la ficha;
  conservar las demás acciones accesibles por controles apropiados. Este reporte
  contradice el comportamiento esperado de doble clic ya descrito en las
  correcciones visuales de Topología: verificarlo en la GUI distribuida antes
  de darlo por resuelto. Comprobar distintos tipos de elementos, selección
  correcta, apertura de datos sin modificaciones implícitas, edición,
  cancelación y guardado sin perder el contexto de la topología.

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

- [x] **P87 · Implementado y verificado.** Reducir las tarjetas de las tomas de red genéricas de pared en
  el diagrama de flujo/topología de LANWIRE a aproximadamente **una cuarta
  parte del tamaño visual actual**, para distinguir su escala de la de equipos
  como switches y routers. Usar como referencia una cuarta parte del área
  ocupada, sin reducir automáticamente ancho y alto al 25 % (lo que supondría
  un área de 1/16). Mantener identificador, puertos y conexiones legibles y
  seleccionables; adaptar anclajes de cables, distribución y límites de
  selección a las nuevas dimensiones. Conservar el doble clic para consultar
  los datos según P85 y verificar diferentes niveles de zoom y varias tomas
  próximas. El cambio afecta a su representación GUI, no a dimensiones físicas,
  identidad, pertenencia al rack ni conexiones del inventario.


## Estado de los cambios de elementos solicitados — 18/10/2026

P74, P76, P77 y P78 completados en fuentes; P66 conservado y ampliado con la
misma validación de ocupación. P82 completado también en su alcance transversal
el 20/10/2026. P88 completado en fuentes/GUI webview;
pendiente de entrega compilada. Las pruebas y contratos se detallan en
`BACKLOG-VERIFICATION.md`.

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

## Desajuste del editor de frentes — 20/10/2026

- [x] **P89 · Media · Completado en fuentes — 20/10/2026.** Alinear el límite
  de altura del editor de frentes con
  las 1–52 U ya admitidas por el inventario. `rack-skins.js` mantiene un máximo
  HTML de 8 y recorta la previsualización a 8; un equipo válido de 12 U abre
  su ficha con `rangeOverflow`, impidiendo guardar su frente.
  Reproducido en Edge con inventario temporal: valor 12, máximo 8, campo inválido.
  Afecta a `gui/rack-skins.js` y `tests/test_rack_skins.py`; depende de la
  ocupación compartida P77 ya resuelta. Riesgo **Medio** por alturas límite,
  previsualización y colisiones; conservar el límite de capacidad del rack
  validado en Core. Añadir regresiones para equipos de más de 8 U y rechazos
  fuera del rango o sin espacio, sin cambiar IDs, puertos ni conexiones.
  Se ha resuelto antes de la ampliación transversal de P82 por afectar a datos
  válidos que ya podían crearse. El campo y la previsualización admiten ahora
  1–52 U; el Core sigue rechazando falta de espacio o colisiones.
  Guardado/reapertura de 9/12/52 U y conservación de puertos y cables verificados.

## Cierre P81/P89 — 20/10/2026

Suite completa del estado final, con Edge y pruebas GUI históricas:
**1.320 pruebas y 645 subpruebas correctas, una omisión POSIX en Windows**.
Cobertura combinada **70,5093 %**; contratos revisados, formato, seguridad,
referencias y catálogo de errores correctos. Evidencia y archivos en
`BACKLOG-VERIFICATION.md`.

Pendientes tras P81/P89: P82 (cerrado en el bloque siguiente), restantes tareas abiertas del backlog,
CI nueva de GitHub y reconstrucción/validación de instalables. Los bloqueos
previos de ciclo de vida de plugins y editor/firma oficial se mantienen.
Las correcciones de este bloque están en las fuentes de `experimental-gui`;
el ejecutable instalado todavía requiere una entrega nueva.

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

Las seis GUI quedan verificadas sin reloj en sus barras inferiores, conservando
fechas y horas de diagnóstico, proyecto, navegación y refresco automático.
Cambios de presentación limitados a `gui/launcher.{html,js}` y
`gui/launcher-prototypes.{html,js}`. Los 287 archivos comparados conservan sus
bytes: todos los fuentes Python y los componentes de fechas de LANIP, LANCTL
y registros de LANMON. Contratos públicos, permisos y datos no cambian.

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

Diagnóstico de LANIP GUI 0.3.4-alpha.2: dos escaneos abortados con
`GUI.DESKTOP.FAILED`, error `0e4FDE31E6`, «no se pudo consultar la tabla ARP del
sistema». La GUI abrió correctamente. El informe no incluye la excepción
original ni permite confirmar si falta el comando en el portátil.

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

Entrada óptica de compañía (2026-11-12): perfil `external.fiber-entry` con un
puerto FIBER real, símbolo circular exclusivo de LANWIRE y conexiones mediante
cables de fibra. Sin modificar el tipo heredado `external.supply`.
Revisión 12/11: punto externo sin recuadro ni pertenencia visual a rack/CPD,
incluso con una ubicación heredada. Prohibida también la asignación al entorno
exterior del rack. Se conserva el puerto real en la vista general, símbolo con
fibras convergentes y contorno discontinuo. Una posición antigua dentro de un
área se coloca fuera de ella al dibujar, sin reescribir el inventario. Pendiente
validación Qt/instalables; pruebas Chromium ES/EN y persistencia documentadas.

## Reporte en programa instalado: LANIP no responde — 20/11/2026

- [ ] Registrar y revisar la incidencia comunicada por el usuario desde el
  programa instalado. Mensaje aportado:

  ```text
  La GUI de LANIP no responde; no se abrirá otra ventana (0eD094FB89)

  Source: LANCTL.Suite.GUI.Launcher
  Code: SUITE.GUI.FAILED
  ID: 0eD094FB89
  ```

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
