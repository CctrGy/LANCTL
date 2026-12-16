# Estabilización de 0.3.5

> Las secciones de beta 1 a la promoción de 0.3.5 son un historial de sus
> respectivas revisiones. La release `v0.3.5` ya está publicada; las condiciones
> históricas sobre su creación no describen el estado actual. El candidato local
> se documenta al final y no reemplaza esa entrega.

Objetivo solicitado: llegar a `0.3.5` estable mediante revisiones
`0.3.5-beta.N`. La primera revisión es `0.3.5-beta.1`, a partir del árbol
local `0.3.5-alpha.1`, conservando los cambios previos de retirada de GUI.

Cada beta debe incorporar correcciones o evidencia de validación concreta.
El número de beta no implica certificación ni publicación. Las comprobaciones
se repiten cuando cambia el código que validan. No se cierra todo el backlog
por cambiar la versión: las limitaciones aceptadas se documentan expresamente.

## Beta 1 — 12/12/2026

- Metadatos de aplicación, builds, empaquetado y referencias sincronizados.
- Pruebas de catálogos del instalador y contrato de idiomas: lectura y escritura
  UTF-8 explícitas para no depender de cp1252 en Windows.
- Rama local: `stabilization/0.3.5-beta.1`. Conserva las modificaciones locales
  anteriores; no se ha creado una Release ni actualizado un programa instalado.
- Ruff, formato, catálogo de errores, referencias CLI/web, idiomas del
  instalador e higiene correctos. `pip check` correcto. Bandit sin hallazgos
  de severidad media o alta; conserva avisos sobre comentarios `nosec` existentes.
- 41 pruebas de los dos módulos de idiomas corregidos pasan en Windows/Python 3.11.
- Corrección del estado remoto: las lecturas comparten el bloqueo de las
  escrituras para impedir que Windows rechace el reemplazo atómico mientras
  otro proceso mantiene abierto el JSON. Reproducido en la suite y en el
  módulo remoto antes del cambio; 64 pruebas correctas y una omisión después.
- Auditoría `python -m pip_audit . --strict`: sin vulnerabilidades conocidas.
- Suite previa a esa corrección: 1768 correctas, un fallo remoto y 53 omisiones
  (691 subtests correctos).
- Suite integrada final: **1769 correctas, 53 omitidas y 691 subtests correctos**,
  Windows/Python 3.11, 354,06 segundos. Comando: `python -m pytest -q --tb=short`.
  Informe: `.tool-reports/stability/pytest-beta1-locked-state.log`. Las omisiones
  no certifican sus flujos en otras plataformas.
- Los seis launchers pasan `--help` y `--version` con datos temporales: 12
  comprobaciones correctas, versión `0.3.5-beta.1`.
- Entorno instalado con `python -m pip install -e .`; `pip check` correcto.
  Los informes locales están en `.tool-reports/stability/`.

Los informes anteriores a esta beta (1769 pruebas correctas, cobertura 72,32 %
y smoke de binarios Windows) son evidencia histórica; no certifican los
metadatos ni los instalables de esta beta.

## Beta 2 — 13/12/2026

- Versión actual: `0.3.5-beta.2`; se conservan las correcciones de beta 1.
- Migración: no copia archivos de bloqueo ni el marcador de finalización del
  origen. Un bloqueo activo no impide arrancar y un fallo a mitad de la copia
  no marca el destino como completado. Dos regresiones con archivos reales.
- Setup: el generador de idiomas emite comentarios Pascal válidos; el compilador
  Inno encuentra también instalaciones por usuario. Compilación con fixtures
  inertes y construcción real del Setup correctas.
- Portable: comprueba la versión de cada ejecutable y aísla datos y secretos.
  ZIP extraído: 12 comprobaciones correctas, demo generada por el ejecutable y
  VLF verificado (`valid: true`). Informes `beta2-final-*` en
  `.tool-reports/stability/`.
- Windows x64: Setup y ZIP locales con hashes verificados. Se construyeron con
  `-AllowDirty`; son artefactos de prueba, sin publicación oficial ni instalación
  sobre el programa del usuario. La instalación/actualización/desinstalación
  completa sigue pendiente en un runner limpio.
- Debian: el campo interno pasa de `0.3.5-beta.N` a `0.3.5~beta.N` para ordenar
  antes de `0.3.5`. El workflow comprueba el campo y el orden con `dpkg`; queda
  pendiente ejecutar esa certificación nativa en amd64 y arm64.
- El workflow de paquetes acepta PR a `main`, toma la versión de las fuentes y
  omite la publicación en PR. Cinco pruebas ejecutan el resolver Bash real,
  incluidos tag, rama estable y rechazo de una versión incoherente.
- Documentación de instalación actualizada a CLI/TUI; se retiran instrucciones
  de Qt y `.run` que ya no corresponden al empaquetado actual.
- Entornos de comprobación aislados con herramientas de `.[dev]`: Python 3.10
  y 3.11. Se corrige el aislamiento de la prueba de apertura CLI y la limpieza
  del autorizador SQLite de inyección de fallo, incompatible con `None` en
  Python 3.10. La prueba conserva el rechazo de COMMIT y las aserciones de rollback.
- Catálogos generados con LF y comprobaciones de bytes exactos. El checkout
  limpio conserva los hashes del manifiesto; antes, la conversión CRLF/LF de
  Git invalidaba los catálogos generados en Windows.
- Recarga de plugins: la espera acotada de limpieza ocurre fuera del bloqueo
  del registro y el arranque de los hilos de limpieza se publica atómicamente.
  Las regresiones impiden activar otra generación antes de terminar el proceso
  y conservan el rechazo cuando vence el plazo. Pruebas posteriores: 133 correctas
  y 2 omitidas en Python 3.10; 156 correctas y 2 omitidas en Python 3.11,
  incluyendo comprobaciones de distribución y del resolver de CI.
- La suite base Windows/Python 3.11 pasó 1778 pruebas y 691 subtests, con 53
  omisiones. Cobertura con ramas: 72,2146 %; cobertura específica de ramas:
  62,1660 %. Los últimos ajustes de runtime/recursos se verifican de nuevo en CI.
- El runner Linux instala xterm/Xvfb para ejecutar la prueba Gio de accesos
  `.desktop` con un terminal real. No se sustituye ni se omite esa prueba.
- Captura remota: durante una ráfaga se cede CPU sin depender del temporizador
  grueso de Windows/Python 3.10. Se mantiene la espera temporizada cuando no hay
  actividad, el plazo de cancelación y el límite compartido de stdout/stderr.
  Reproducción con 16 MiB emitidos y temporizador grueso: antes agotaba 10 s;
  después, 0,125 s y 64 KiB retenidos. Regresión de proceso real añadida.
  Migración/captura/HTTP/control raíz: 29 pruebas correctas y una omisión en
  cada Python 3.10/3.11. La inyección de fallo normaliza los alias 8.3 de rutas
  temporales para comprobar el mismo destino real en Windows.
- El Setup retira ejecutables/accesos GUI heredados por nombres concretos;
  la actualización nativa comprueba esa retirada y conserva un archivo ajeno.
  Las descripciones de Core/PATH usan las claves bilingües existentes.
- Revisión integrada con `main`: [PR #35 en borrador](https://github.com/CctrGy/LANCTL/pull/35),
  rama `stabilization/0.3.5-beta.2`. Certificación final de matrices y paquetes
  en curso. Los binarios locales previos son evidencia de prueba; las nuevas
  fuentes requieren sus propios artefactos de CI.

## Beta 3 — 13/12/2026

- La beta 2 supera la certificación de paquetes Windows, Linux amd64 y arm64:
  instalación, actualización, launchers y desinstalación. Run de paquetes:
  `49042336951`. Linux y Windows/Python 3.11 superan la suite completa;
  Windows/Python 3.10 registra un fallo de recuperación remota entre 1796 pruebas.
- Las lecturas de configuración de Access comparten ahora el bloqueo de los
  escritores. Una regresión concurrente exige esperar al final de la transacción
  y no observar su estado intermedio. Pruebas de Access, recuperación, políticas
  e instaladores: 112 correctas y 2 omisiones en Windows/Python 3.10.
  El fallo previo de recuperación no se reprodujo en 20 repeticiones locales;
  la nueva matriz completa sigue siendo necesaria.
- El bootstrap Linux instala el tarball como código del sistema, con propietario
  root y directorio accesible, y usa datos XDG por usuario. La extracción manual
  conserva el marcador y sus datos portátiles. La certificación nativa ejecuta
  ambos modos en amd64 y arm64 usando el archivo recién construido.
- La desinstalación online propaga el código de salida nativo en Windows y
  respeta `--yes` en Linux; pruebas sin privilegios ni acceso a red.
- Metadatos sincronizados a `0.3.5-beta.3`. Certificación final pendiente sobre
  este commit; no se ha publicado una versión estable.

## Beta 4 — 13/12/2026

- La beta 3 supera la construcción y certificación nativa completa de Setup/ZIP
  Windows y DEB/tarballs Linux amd64/arm64 (run `49043829088`). Los tarballs
  funcionan extraídos como portátiles y mediante el bootstrap del sistema,
  con permisos de usuario normal y datos XDG fuera del código.
- Suite Linux beta 3: 1826 pruebas correctas y 29 omisiones; cobertura con
  ramas 72,03 %. Windows requiere corregir el aislamiento de ProgramFiles en
  la prueba del desinstalador y el fallo remoto intermitente de Python 3.10.
- La repetición local reproduce el fallo remoto en la quinta pasada del módulo.
  El diagnóstico del hijo identifica `WinError 5` al reemplazar su JSON de estado,
  incluso con los lectores cooperativos sincronizados.
- Las escrituras atómicas reintentan durante un máximo de un segundo solo
  los errores de acceso/compartición Windows 5, 32 y 33. Se conserva el archivo
  anterior hasta el reemplazo y se propaga cualquier fallo persistente; POSIX
  y los demás errores conservan su comportamiento. Una prueba Windows mantiene
  abierto un lector real, exige que el escritor espere y verifica el contenido
  completo tras cerrarlo. Otra prueba comprueba agotamiento acotado y limpieza.
- Pruebas iniciales de transacciones y recuperación: 53 correctas en
  Windows/Python 3.10. Metadatos sincronizados a `0.3.5-beta.4`; la matriz y
  los artefactos de esta revisión deben certificarse antes de promoverla.

## Preparación de 0.3.5 — 13/12/2026

- La beta 4 supera todos los jobs de CI (`49044939653`), seguridad
  (`49044939614`) y paquetes nativos (`49044939641`). Los jobs de publicación
  se omiten en PR: estas comprobaciones no publican una Release.
- Windows/Python 3.10 y 3.11: **1801 pruebas y 691 subtests correctos**, con
  56 omisiones por plataforma en cada matriz. Linux: **1827 correctas y 30
  omisiones**, cobertura con ramas **72,0411 %** en la validación de paquetes.
- El módulo remoto supera doce pasadas locales completas en Python 3.10:
  528 ejecuciones correctas después del reintento acotado de reemplazo Windows.
  Importación/persistencia/proyectos: otras 86 pruebas correctas en Python 3.11;
  transacciones/migración/límites de datos: 38 y 17 subtests correctos.
- Setup y ZIP Windows, DEB y tarballs Linux amd64/arm64 superan la certificación
  nativa. Se comprueban los seis launchers, instalación, actualización,
  desinstalación y conservación de datos; los tarballs verifican ambos modos.
- Se declara `0.3.5` y se sincronizan los metadatos. Esta promoción no cambia
  el comportamiento certificado de beta 4. Las fuentes finales deben volver
  a superar CI antes de integrarse en `main` y crear `stable/0.3.5`.

### Validación de main: sincronización de la prueba del temporizador

La primera validación de `main` (`49046721192`) detecta una carrera en el test
del guardado físico temporizado: modifica `_deadlines` sin el bloqueo del worker.
Un tick concurrente puede sobrescribir el plazo inyectado con su instantánea
anterior y posponer el reintento cinco minutos. El test sincroniza ahora esas
modificaciones con `session._lock`, fuerza y comprueba el primer fallo, y sigue
exigiendo que el hilo real reintente en cuatro segundos y termine con la sesión.
No se amplía el timeout ni se cambia el comportamiento del producto. La rama
estable permanece sin crear mientras se valida esta corrección de la prueba.

La validación de la PR #36 detecta además que el registro global de locks de
`test_import_acquires_all_targets_before_snapshot` incluía actividad de plugins
ajena al destino importado. Se acota la instrumentación a ese directorio,
normalizando rutas, y se añade un lock ajeno explícito para probar el aislamiento.
La aserción conserva los tres locks esperados y su orden exacto. La inyección
de escrituras de la prueba de prevalidación se acota al mismo destino, dejando
pasar las escrituras reales de otros hilos. No se modifica la importación.

## Criterios exigidos para 0.3.5 estable

Los resultados del commit final se consultan en los checks de la
[PR #35](https://github.com/CctrGy/LANCTL/pull/35) y en el
[workflow de distribución](https://github.com/CctrGy/LANCTL/actions/workflows/release.yml).
La rama `stable/0.3.5` solo se crea desde `main` validado; su workflow vuelve
a comprobar las fuentes y los instalables antes de publicar.

- Suite completa sobre las fuentes finales en Windows y Linux, con las
  versiones Python de CI; revisar cada omisión según su plataforma.
- Cobertura de ramas conforme al umbral de CI (60 %).
- Ruff, formato, seguridad de fuentes y dependencias, catálogos,
  referencias, idiomas, higiene y diferencias Git correctos.
- Recorridos CLI/TUI de los seis launchers, proyectos VLF y persistencia,
  credenciales, monitorización y plugins sin regresiones bloqueantes.
- Construir y comprobar Setup/portable Windows y DEB/tarballs Linux
  amd64/arm64; verificar instalación, actualización y desinstalación.
- Revisar `KNOWN-ISSUES.md` y clasificar los problemas pendientes que
  afecten a integridad de datos, seguridad o flujos soportados.
- Tras integrar y validar el commit final, declarar `0.3.5`, sincronizar
  los metadatos y seguir el procedimiento de `DEVELOPMENT-RULES.md` para
  la rama inmutable `stable/0.3.5` y sus artefactos.

Las limitaciones documentadas de herramientas opcionales, permisos de red y
plugins heredados se conservan expresamente; no equivalen a funciones nuevas
certificadas por esta estabilización. La evidencia oficial de una publicación
es su tag, revisión, artefactos y sumas SHA-256 en GitHub Releases.


## Identificación 0.3.5-beta.5

Se corrige la numeración del checkpoint local a `0.3.5-beta.5`, dado que
las betas 3 y 4 ya existían en el historial remoto. Este cambio de identificación
no basta por sí mismo como certificación. Este candidato integra también las correcciones de main hasta 41d7872 y añade los gates completos de aceptación CLI. Conserva el README revisado y no sustituye la release 0.3.5 existente.


## Candidato local 0.3.5-beta.8 — 16/12/2026

Se ha elegido `0.3.5-beta.8` para identificar la siguiente entrega candidata de
la serie local. La elección conserva los checkpoints beta.6 y beta.7; no
renombra su historial ni implica una release publicada o una aprobación global.
La base observada durante la conciliación es `6a5347e` más cambios locales. El
commit final y su inventario deben fijarse antes de atribuirle verificaciones.

La [release `v0.3.5`](https://github.com/CctrGy/LANCTL/releases/tag/v0.3.5)
ya publicada conserva sus artefactos y su identidad. Las prereleases
`0.3.5-beta.N` ordenan antes de `0.3.5` estable; este candidato no constituye una
actualización superior de ese canal. La futura versión estable se decidirá por
separado; no se reutilizarán ni moverán `v0.3.5` o `stable/0.3.5` para este árbol.

### Evidencia local y fronteras revisadas

| Revisión | Evidencia aceptada en su frontera | Lo que no certifica |
| --- | --- | --- |
| T05-06 | Checkpoint de integración de fuente: 2.620 casos aprobados, 57 omitidos y 691 subtests; 178 registros CLI correctos y diez checks registrados. | Commit limpio, cambios posteriores, CI remota, binarios, instalación o validación global. |
| T12-12 | Delta de dos workflows con tres inserciones de `finish.sh`; ocho comprobaciones `bash -n` y dos módulos con 17 pruebas aprobadas. | ShellCheck real, semántica del Python embebido, señales, ejecución del helper o release. |

Estas cifras proceden de informes locales de integración y revisión, no de una
nueva ejecución al redactar esta sección. En T05-06 el JUnit tiene 2.677 nodos
`testcase` (2.620 aprobados y 57 omitidos); su atributo `tests=3368` incluye los
691 subtests. No deben presentarse como 3.368 pruebas independientes aprobadas.
La procedencia acotada, las omisiones y la diferencia entre pytest usado en el
checkpoint y el pin de CI permanecen declaradas en el expediente de revisión.

Los 702 archivos fuente contrastados en esas revisiones no acreditan por sí
solos los cambios documentales posteriores. T12-12 tampoco hereda la suite
completa T05-06 como prueba de sus nuevos bytes de workflows. La consolidación
debe fijar commit, diff, inventario y herramientas reales de la nueva frontera.

### Condiciones pendientes para evaluar el candidato

- Conciliar la rama de trabajo y `main`, preservando las modificaciones ajenas,
  y regenerar las referencias después de consolidar parsers y documentación.
  El catálogo web también incorpora resúmenes de `docs/BACKLOG.md`.
- Ejecutar los gates sobre las fuentes finales: matriz Windows/Python 3.10 y
  3.11, Linux según CI, aceptación CLI, cobertura y controles de formato,
  seguridad, idiomas, catálogos, referencias e higiene. Registrar omisiones.
- Disponer de una toolchain compatible y ejecutar ShellCheck real; `bash -n`
  no lo sustituye. Construir y comprobar Setup/ZIP Windows y DEB/tarballs
  Linux amd64/arm64 con sus propios hashes y recorridos de instalación,
  actualización, desinstalación y conservación de datos.
- La mitigación T03-20 deshabilita temporalmente SSH `--native` y mantiene la
  sesión gestionada con huella fijada; está pendiente de revisión independiente.
  Siguen pendientes las garantías de OpenSSH, cuentas/ACL y servidores reales.
- Mantener explícitos los límites `trusted`: revocar acceso al Core no termina
  automáticamente hilos heredados; la confirmación global y la migración de
  paquetes no quedan certificadas por estas revisiones. Una identidad oficial
  no sustituye un paquete firmado ni la confianza de su editor.
- Mantener el descubrimiento profundo como resultado potencialmente parcial,
  con VRF distinto de `default` fuera del alcance revisado y sin certificación
  de topología física completa sobre switches o redes reales.

Los resultados sintéticos de rendimiento y las pruebas de paletas no son
mínimos universales ni certificación de toda terminal o plataforma. Las
plataformas objetivo documentadas son Windows x64, Linux amd64/arm64 y Raspberry
Pi OS de 64 bits; su mención no certifica los paquetes actuales. La matriz final
y los problemas abiertos deben revisarse antes de declarar una nueva estable.

Las fuentes públicas `.web/` conservan la selección de la release publicada
`v0.3.5`. El sitio de presentación y su sincronización de plugins tienen un
workflow independiente; una publicación web correcta no valida el producto.
