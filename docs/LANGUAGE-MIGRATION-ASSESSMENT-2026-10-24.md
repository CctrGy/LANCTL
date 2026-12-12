# Viabilidad de migración y arquitectura multilenguaje — 24/10/2026

Evaluación de LANCTL en `9f0722c8f15c03cd55e80ac5d6809b94b3db6bf0`, versión
`0.3.4-alpha.1`: migración a C#/.NET, Rust o Go; combinación por responsabilidades;
y bibliotecas Python propias implementadas en C/C++. Es una propuesta técnica,
no una decisión de plataforma ni una implementación autorizada de la migración.

## Dictamen

Las tres alternativas son técnicamente posibles. Para el estado actual recomiendo
**conservar Python y la GUI web, corregir la integridad y autorización, delimitar
los servicios y medir antes de extraer componentes**. Una extensión nativa pequeña
es una primera evaluación más acotada que reescribir los aproximadamente 53.400
renglones de Python de producción. Añadir C#, Rust, Go y C++ simultáneamente no
tiene una ventaja demostrada para LANCTL y multiplica las fronteras que mantener.

Una arquitectura híbrida puede ser permanente: Python para coordinación y
adaptadores existentes, HTML/CSS/JS para presentación, y un componente compilado
para una responsabilidad que lo justifique. Si posteriormente se decide trasladar
el Core, se escogería **un** lenguaje principal mediante una prueba comparable.
Las bibliotecas en proceso y los ejecutores en otro proceso son alternativas
distintas: las primeras reducen transporte; los segundos permiten aislar fallos y
confirmar terminación. Ninguna evita por sí sola errores de permisos o transacciones.

## Inventario examinado y coste de transición

Conteo estático de archivos, incluyendo comentarios y líneas vacías; no equivale
a lógica funcional ni permite calcular por sí solo un plazo:

| Área | Archivos Python | Líneas |
| --- | ---: | ---: |
| Core | 94 | 16.935 |
| LANIP | 90 | 17.901 |
| LANWIRE | 30 | 6.313 |
| LANACCESS | 23 | 4.270 |
| LANMON | 23 | 3.854 |
| LANRACK / suite / bootstrap / infraestructura / compartido / inicialización | 37 | 4.139 |
| Total producción | 297 | 53.412 |
| Pruebas Python | 142 | 27.124 |

La GUI añade 33 archivos HTML/CSS/JS y 6.212 líneas. También hay herramientas,
instaladores, servicios y workflows. La revisión transversal siguió las rutas de
datos y tareas; no representa una prueba exhaustiva de cada función o equipo físico.
Inventario local: `.tool-reports/migration-inventory-20261024.json`.

Dependencias declaradas en `pyproject.toml`: Netmiko, Paramiko, cryptography,
pyserial, defusedxml, manuf, Rich y colorama; pywebview para GUI. El coste no se
limita a traducir sintaxis. LANCTL conserva seis launchers, aliases, CLI/TUI/GUI,
plugins, acceso remoto y distribución Windows/Linux, con Linux amd64/arm64.
Apple queda fuera del soporte requerido por las reglas del proyecto.

## Comparación de C#/.NET, Rust y Go

Las valoraciones siguientes son juicio arquitectónico sobre este repositorio;
no proceden de benchmarks ni de una evaluación de experiencia del equipo.

| Candidato | Encaje en LANCTL | Trabajo que no desaparece | Coste/riesgo de migración completa |
| --- | --- | --- | --- |
| C#/.NET | Candidato para Core tipado, servicios, configuración, autorización y tareas. | Puente GUI compatible con Linux, TUI, servidor SSH, controladores de equipos y plugins Python. | Alto; primera opción a probar para trasladar reglas y servicios si se decide salir de Python. |
| Rust | Candidato para componentes nativos acotados, parsers y ejecución con control de recursos; Tauri permite estudiar un host para la GUI web. | Ownership y concurrencia requieren diseño explícito; persistencia, permisos, drivers y compatibilidad siguen siendo trabajo del proyecto. | Alto/muy alto para todo el producto; más acotado para una biblioteca o ejecutor. |
| Go | Candidato para servicios y ejecutores de red con concurrencia; Wails permite estudiar un host web. | Puente GUI, TUI, contratos Python, comportamiento de dispositivos y empaquetado nativo. | Alto; alternativa a .NET para un Core centrado en servicios, sin necesidad de añadir ambos. |

.NET ofrece servicios de fondo multiplataforma, pero WPF es exclusivo de Windows:
no cubriría por sí solo el soporte Linux de LANCTL.
[Worker services](https://learn.microsoft.com/en-us/dotnet/core/extensions/workers),
[WPF](https://learn.microsoft.com/en-us/dotnet/desktop/wpf/overview/).

Rust usa ownership y tipos para detectar determinadas clases de errores de memoria
y concurrencia. Esto no demuestra corrección de una transacción entre archivos ni
de una autorización. Tauri puede empaquetar ejecutables auxiliares, incluso Python,
con binarios específicos para cada destino.
[Concurrencia en Rust](https://doc.rust-lang.org/book/ch16-00-concurrency.html),
[Tauri sidecars](https://v2.tauri.app/develop/sidecar/).

Wails soporta Windows y Linux, con WebView2 en Windows y GTK/WebKit en Linux; por
tanto una GUI Go no elimina todas las dependencias nativas. Go dispone de cliente
y servidor SSH, pero esa disponibilidad no reproduce automáticamente los perfiles
y comportamiento multivendor de Netmiko.
[Wails](https://wails.io/docs/gettingstarted/installation/),
[SSH en Go](https://pkg.go.dev/golang.org/x/crypto/ssh),
[Netmiko](https://github.com/ktbyers/netmiko).

## Arquitectura híbrida propuesta para evaluar

La división debe seguir responsabilidades, no asignar un lenguaje a LANWIRE,
otro a LANRACK y otro a LANIP. Los tres modifican entidades y proyectos comunes.
Duplicar sus reglas facilitaría estados contradictorios.

```mermaid
flowchart TD
    UI[CLI / TUI / GUI web existentes] --> CORE[Core y servicios comunes Python]
    CORE --> DATA[Propietario de escrituras por ámbito de datos]
    CORE --> NATIVE[Biblioteca nativa opcional: cálculo puro]
    CORE --> WORKERS[Ejecutores aislados: red y plugins]
    DATA --> STATE[JSON / SQLite / VLF compatibles]
    WORKERS --> RESULTS[Resultados con proyecto, revisión e identidad de tarea]
    RESULTS --> CORE
    CORE --> EVENTS[Eventos confirmados y consulta de estado]
    EVENTS --> UI
```

Es un destino conceptual, no el diagrama de la implementación actual. Al principio
el Core permanece en Python. El propietario común de escrituras requiere una
refactorización: hoy existen varios escritores y no basta añadir una biblioteca.
Si se extrae un servicio, su interfaz debe permitir reemplazar su implementación
sin duplicar las reglas en los clientes. No se propone desplegar microservicios
de red ni añadir infraestructura externa para una aplicación de escritorio.

### Sincronización y proyecto compartido

«Sincronizado» debe significar **estado coherente**, sin bloquear todos los procesos
durante tareas largas. Propuesta que requiere contrato y pruebas antes de adoptarse:

- Una autoridad del proyecto activo por ámbito autorizado; distinguir usuario
  interactivo, portable y cuenta del servicio. No mezclar usuarios por compartir
  una máquina. Un dueño por almacén puede gestionar varios proyectos simultáneos.
- Cada operación lleva `projectId`, revisión esperada, identidad de sesión/tarea y
  generación. La identidad de usuario procede del canal autenticado; no se confía
  en un campo que envíe el cliente. El servicio verifica permiso por acción.
- El cambio A → B se confirma en la autoridad y publica una revisión ordenada.
  Todos los launchers conectados pasan a B, invalidan vistas antiguas y confirman
  recepción; uno desconectado se reconcilia con un snapshot al volver. No se
  promete simultaneidad física entre ventanas ni éxito global si falta confirmar.
- Una tarea ya iniciada en A nunca pasa a escribir en B porque cambie la selección.
  Se termina en A o se cancela con confirmación según una política explícita.
  Las respuestas tardías de A no se aplican a la vista de B.
- Comandos cortos pueden tener respuesta directa. Trabajos largos devuelven una
  identidad y publican progreso/resultado. Cola acotada, deadlines, cancelación,
  estados de arranque/parada y reconciliación tras caída forman parte del contrato.
- El guardado y el evento que lo anuncia deben poder recuperarse conjuntamente.
  Deduplicación por operación y revisión; no prometer «exactamente una vez» para
  acciones de red. Tras una respuesta perdida puede haber resultado desconocido:
  consultar/reconciliar antes de repetir WOL, SSH u otro efecto.
- Si el propietario cae, conservar datos confirmados y mostrar indisponibilidad;
  no habilitar silenciosamente escritores alternativos. Recuperación con journal,
  identidad de propietario y exclusión del SO, no solamente un PID en un archivo.

El transporte inicial de procesos puede ser IPC local autenticado, con mensajes
versionados y límites de tamaño. Elegir framing y tipos numéricos/temporales antes
de implementarlo. No hace falta imponer gRPC para demostrar la viabilidad.
`core/plugins/runtime_protocol.py` ya define JSON tipado y generaciones, pero usa
`multiprocessing.Pipe`, `send_bytes`/`recv_bytes` y nombres de contratos Python:
**no es todavía un transporte interoperable listo para cualquier lenguaje**.
Debe mantenerse un adaptador para versiones existentes si se generaliza.

## Bibliotecas Python propias implementadas en C/C++

**Es viable y es la opción incremental que evaluaría primero**, si el perfil de
ejecución identifica una operación costosa. La API pública seguiría en Python;
un adaptador privado llamaría a una extensión compilada `.pyd` en Windows o `.so`
en Linux. No exige convertir launchers, migrar datos ni introducir otro servicio.
Python documenta expresamente extensiones en C y C++.
[Extender CPython](https://docs.python.org/3.10/extending/extending.html).

Para C++ se puede evaluar pybind11; para una biblioteca con interfaz C existente,
la API C de Python o ctypes/cffi. No adoptar todos a la vez. C++ con RAII puede
ayudar a gestionar recursos, pero no elimina corrupción de memoria ni hace
segura una entrada no validada. Un módulo importado comparte proceso y privilegios
con LANCTL: un fallo nativo puede cerrar el host. Para ejecución no confiable o
cancelación forzosa, conservar el aislamiento de procesos y sus permisos.

| Posible componente | Evaluación previa | Decisión provisional |
| --- | --- | --- |
| Índices, búsqueda o transformaciones masivas de inventario | Medir tiempo CPU, volumen real y coste de copiar datos Python/C++. | Candidato si domina un bucle o algoritmo propio. |
| Cálculo de grafos/topología y geometría de racks | Separar cálculo puro de edición, proyecto y presentación. No se ha demostrado un cuello de botella. | Candidato a benchmark, no trabajo de GUI-DESIGN ni función nueva. |
| Análisis por lotes de resultados de monitor | Medir agregación en Python frente a SQL/indexación; fijar semántica histórica. | Considerar solo tras resolver DT-04/08 y medir. |
| Sondeos y automatización SSH | Separar esperas de red de cálculo; conservar drivers y credenciales. | No portar el escáner completo suponiendo que C++ elimina la latencia de red. |
| Guardado, rollback y proyecto compartido | DT-01/02/07 son fallos de coordinación y recuperación. | Corregir el diseño; no usar C++ como sustituto de transacciones. |
| Cifrado, compresión y SQLite | Revisar bibliotecas y consultas existentes antes de duplicarlas. | Reutilizar implementaciones existentes; no crear criptografía propia. |

Reglas para una primera extensión:

1. Contrato pequeño y determinista: entradas/salidas explícitas, límites, Unicode,
   overflow, orden, redondeo y errores definidos. Procesar lotes; evitar una llamada
   por atributo o copias de todo el inventario que consuman la ganancia.
2. Wrapper Python conserva importaciones, firmas, IDs y origen de errores. El
   código nativo no obtiene el proyecto global, permisos ni credenciales por su
   cuenta, y no escribe directamente almacenes compartidos.
3. Liberar el GIL solo durante cálculo nativo que no accede a objetos Python,
   gestionando lifetime y sincronización. pybind11 **no lo libera automáticamente**.
   Una llamada C++ no hace por sí sola que todos los hilos Python ejecuten en paralelo.
   [GIL y pybind11](https://pybind11.readthedocs.io/en/stable/advanced/misc.html).
4. Acordar presupuesto de memoria y cancelación por bloques para trabajo largo.
   No se puede matar de forma segura una función nativa arbitraria en un hilo del
   host. Evitar hilos nativos persistentes en la primera prueba.
5. Compilar y probar cada SO/arquitectura y las versiones Python soportadas, e
   incluir la extensión y sus dependencias en PyInstaller/instaladores. No exigir
   compilador al usuario final. Evaluar un paquete nativo separado para no cambiar
   todo el build de LANCTL. CMake con scikit-build-core es una opción de empaquetado,
   pendiente de seleccionar una versión estable compatible.
   [scikit-build-core](https://scikit-build-core.readthedocs.io/en/stable/).
6. No asumir compatibilidad binaria entre versiones menores de Python. `abi3`
   requiere usar realmente Limited API/Stable ABI y sigue dependiendo de plataforma;
   no se presume disponible en el binding elegido. Para el prototipo, presupuestar
   builds específicos y probarlos.
   [Estabilidad de la API C](https://docs.python.org/3.10/c-api/stable.html).
7. Comparar resultados con la implementación Python, incluida entrada inválida;
   pruebas de límites, sanitizers y fuzzing del código nativo. Medir tiempo total,
   CPU, memoria, arranque y tamaño del instalador en Windows/Linux.
8. Conservar fallback Python cuando tenga semántica idéntica y no oculte errores.
   Si la extensión falla al cargar, informar qué implementación se usa; un fallo
   durante una operación con efectos no autoriza repetirla automáticamente.

No hay benchmarks de C/C++ en esta entrega y no se promete un factor de mejora.
Tampoco se introducen toolchains ni dependencias en el repositorio.

## Contratos que condicionan cualquiera de las alternativas

| Superficie / archivos | Exigencia para la transición | Riesgo |
| --- | --- | --- |
| `core/persistence.py`, `projects/workspace.py`, `vlf.py` | Preservar JSON, SQLite, entradas ZIP, hashes, schemas y recuperación. Un solo propietario por almacén durante coexistencia; no dos runtimes escribiendo sin coordinación. | Alto |
| `core/vault_crypto.py`, adaptadores de secretos Windows | Leer/escribir `LANCTLVAULT2`, Scrypt/AES-GCM y contexto DPAPI existente; fixtures sintéticos cruzados, rechazo de contraseña errónea. No trasladar secretos a logs ni cambiar algoritmos incidentalmente. | Crítico |
| `core/plugins/*`, `plugin_storage.py` | Imports/callbacks Python no sobreviven intactos retirando Python. Mantener runtime/puente o versionar y migrar plugins. No crear confianza ni editor oficial por cambiar lenguaje. | Crítico |
| `apps/access/*`, comandos y servicios de dominio | Autorización por efecto en el propietario; autenticación del IPC y revocación. DT-12 debe cerrarse antes de ampliar la ruta de ejecución. | Crítico |
| `core/desktop.py`, `apps/suite/gui.py`, `gui/*.js` | Mantener envoltorios, `project_call`, contexto, eventos y ciclo de ventanas; reemplazar pywebview requiere un adaptador aunque se reutilice HTML/CSS/JS. | Alto |
| CLI, TUI, `bootstrap/*`, Rich, servicios SSH/serial | Conservar comandos, alias, códigos de salida, entrada interactiva, terminal y comportamiento por plataforma. No existe conversión automática del TUI. | Alto |
| `core/events*`, funciones/tareas, catálogo de errores | Conservar IDs públicos `a.b.c.d` y origen; versionar incompatibilidades. Extender el generador a puntos nativos si existen: no perder errores porque ya no estén en `.py`. | Alto |
| `LANCTL.spec`, `packaging/*`, `.github/workflows/*` | Builds y pruebas reproducibles por plataforma; instalación, portable, servicios, actualización y desinstalación. Conservar ramas estables inmutables. | Alto |

Los tests que importan y simulan objetos Python necesitan adaptarse si se retira
esa implementación. Las pruebas de CLI, ficheros, RPC y navegador pueden servir
como contratos independientes del lenguaje. No basta mantener el mismo nombre de
función: importan errores, efectos, permisos, orden y cierre.

## Plan propuesto y dependencias

Solo se completa aquí la evaluación documental inicial de MIG-01. Las pruebas de
concepto y cambios de arquitectura siguientes **no están iniciados**.

| Orden / tarea | Objetivo y archivos a revisar | Dependencias | Riesgo / impacto |
| --- | --- | --- | --- |
| MIG-02 · Perfil y límites | Medir rutas reales de `apps/ip`, `apps/monitor`, `apps/wire`, VLF e historial; distinguir CPU, disco, red y tamaño de datos. | Fixtures sintéticos y escenarios reproducibles; no necesita reescribir el Core. | Bajo para medir; evita optimizar la ruta equivocada. |
| MIG-03 · Contratos y coordinación | Catálogo de API/CLI/IPC/datos; propuesta de propietario, revisiones, permisos, tareas y reconexión. `core`, servicios y tests de contrato. | REF-ACCESS-wol-permissions, REF-DATA-import/workspace y REF-MON-context/lifecycle deben resolverse antes de usar estas rutas como referencia correcta. El diseño puede avanzar. | Alto; todos los launchers y plugins. |
| MIG-04 · Prototipo nativo acotado | Un cálculo puro medido, wrapper Python, paquete C/C++ aislado y prueba diferencial de build/contrato. No escoger la función antes del perfil. | MIG-02, contrato de esa función; no depende de migrar todo el coordinador. | Medio; añadir memoria nativa y matriz de builds. |
| MIG-05 · Comparación de Core | Solo si el objetivo sigue siendo trasladar el Core: misma operación de lectura VLF y trabajo cancelable en .NET, Rust y Go; evaluar puente GUI y Python. | MIG-03; criterios y fixtures iguales; sin acciones reales duplicadas. | Medio para prototipos, Alto para adopción. |
| MIG-06 · Decisión y plan de adopción | Comparar rendimiento completo, complejidad, packaging, experiencia del equipo y reversibilidad. ADR y lotes con presupuesto. | Resultados de MIG-02/04; MIG-05 si se evalúa salir de Python. | Alto; autorizar por separado la implementación elegida. |

Para admitir un componente: equivalencia de contratos y mínimo privilegio, mejora
medible en la carga elegida sin regresión inaceptable en cargas pequeñas, memoria
acotada, cierre verificable y build Windows/Linux. Los umbrales numéricos se fijan
con el baseline, antes de comparar candidatos. Si la ventaja es marginal, se
mantiene Python. Si domina red/disco o el algoritmo, se corrige esa causa primero.

La migración completa tiene alcance alto y coste de mantenimiento permanente.
No se ofrece una cifra de semanas sin conocer equipo, plataformas de prueba y
resultados del piloto. El coste futuro de cada lenguaje incluye toolchain,
dependencias, depuración, contratos y distribución, además de escribir código.

## Estado y evidencia

No se han cambiado fuentes, GUI-DESIGN, permisos, contratos, formatos ni versión.
La auditoría encontró 12 defectos y 7 riesgos adicionales, registrados por separado
en [DATA-TASKS-AUDIT-2026-10-24.md](DATA-TASKS-AUDIT-2026-10-24.md) y
[BACKLOG.md](BACKLOG.md). Cambiar de lenguaje no los da por resueltos.

Verificación local, incidencias de la referencia generada y límites de cobertura:
[BACKLOG-VERIFICATION.md](BACKLOG-VERIFICATION.md). No se compilaron prototipos de
los lenguajes candidatos ni se certificó hardware, CI remoto o una versión estable.
