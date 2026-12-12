# LANCTL — GUI experimental

> **PROTOTIPO EXPERIMENTAL — NO ES UNA VERSIÓN ESTABLE.**
> Rama `experimental-gui`, versión **0.3.4-alpha.8**. Para pruebas de la GUI en
> Windows x64: [descargas e instrucciones](docs/RELEASE-0.3.4-alpha.8.md).
> La versión estable sigue disponible en [Releases](https://github.com/CctrGy/LANCTL/releases/latest).

Interfaces de los seis launchers: [CLI y TUI](docs/LAUNCHER-INTERFACES.md).

Descubrimiento opcional de agentes: [LanEcho: escaneo, filtros y configuración](docs/LANECHO.md).

Centro de administración GUI: `lanctl --gui`; consulta [GUI de LANCTL](docs/LANCTL-GUI.md).

Interfaz de escritorio de LANIP: [GUI de LANIP](docs/LANIP-GUI.md).
Se ejecuta con `lanip --gui` y se incluye en los instaladores de Windows de
0.3.3. Linux conserva la distribución CLI/TUI.

La integración de desarrollo con ProjectDock está documentada en
[Gestión del repositorio con ProjectDock](repositoryTerminal/projectdock/README.md).
La migración conserva los accesos anteriores mientras se valida su equivalencia.

Suite CLI/TUI para descubrir, inventariar, diagnosticar y administrar
infraestructuras LAN desde Windows, Linux y Raspberry Pi OS.

La [LANCTL Reference](reference/index.html) ofrece un índice web con búsqueda,
sintaxis, opciones y ejemplos de todos los launchers y comandos, además de
proyectos VLF, plugins LCP y el catálogo de documentación.

> Versión de esta rama: **0.3.4-alpha.8**, GUI experimental, no estable.
> Consulta las [notas de prueba](docs/RELEASE-0.3.4-alpha.8.md).
> Conserva copias de seguridad; no utilices el programa como única fuente de inventario.

### Cambios de 0.3.3

- GUI de escritorio de LANIP incluida en Windows, con inventario, escaneo y proyectos.
- Sesiones y coordinación entre aplicaciones, consolas y seguimiento de registros.
- Correcciones de seguridad de plugins, acceso remoto, SSH y autorización.
- Correcciones de integridad de proyectos, escrituras concurrentes y monitorización.

### Cambios previos de 0.3.2-beta.4

- LANACCESS amplía la gestión CLI/TUI de credenciales y almacenes cifrados portables.
- LANMON separa sus comandos y añade un visor de registros de programa y proyecto.
- LANWIRE incorpora las mejoras de topología, paneles e interconexiones de experimental.
- El guardado de proyectos compara semánticamente los miembros de grupos para evitar
  restauraciones incorrectas por diferencias de orden.
- Referencias, completado de terminal y controles de calidad actualizados.

### Mejoras previas de 0.3.1-beta.3

- LANCTL Reference reorganizada por categorías y por acciones, con guías paso a paso.
- Cada entrada de Reference indica la versión en la que fue verificada y admite
  límites de compatibilidad para comandos incorporados o retirados.
- Diseño configurable del TUI: posición y altura del panel CLI y anchuras de columnas.
- La columna `USERS` relaciona credenciales y protocolos sin mostrar secretos.
- Políticas configurables para conservar, ocultar durante la sesión u olvidar dispositivos
  desconectados, con protección de `GATEWAY` y `BRODCAST`.
- Migración segura a documentos JSON versionados para automatización, monitorización y
  perfiles Cisco, conservando compatibilidad con datos anteriores.
- Lectura de teclas POSIX más robusta ante secuencias fragmentadas y teclas de función.
- Presentación homogénea de los nombres de grupos en mayúsculas y confirmaciones del TUI
  visibles incluso con el panel CLI configurado a su altura mínima.

Los binarios publicados son autocontenidos y no requieren Python.

Las normas de ramas, compatibilidad, errores, distribución del código y
publicación de instaladores están centralizadas en
[`docs/DEVELOPMENT-RULES.md`](docs/DEVELOPMENT-RULES.md).
La [lista de verificaciones de desarrollo](docs/DEVELOPMENT-CHECKLIST.md) detalla
qué implementar y comprobar al crear o modificar código, incluidos idiomas,
errores, datos, interfaces y pruebas.
Las herramientas externas de análisis y arquitectura se explican en
[`docs/DEVELOPMENT-TOOLS.md`](docs/DEVELOPMENT-TOOLS.md).

## Aplicaciones

| Ejecutable | Ámbito |
| --- | --- |
| `lanctl` | Orquestador raíz de la suite |
| `lanip` | Descubrimiento, inventario IP/MAC, diagnóstico y TUI principal |
| `lanwire` | Cableado, puertos, paneles y topología física |
| `lanrack` | Salas técnicas, racks, unidades U y equipos |
| `lanaccess` | Usuarios, credenciales y acceso remoto |
| `lanmon` | Monitorización, eventos, incidencias e historial |

Cada aplicación puede iniciarse directamente o mediante el orquestador:

```text
lanip list --active
lanctl lanip list --active
lanwire list
lanctl lanwire list
lanrack --tui
lanaccess --tui
lanmon status
```

Los comandos de un dominio no se mezclan con los demás. `list`, `scan`,
`element` y `project` pertenecen a `lanip`, no al ejecutable raíz.

## Estado actual

CLI y TUI siguen siendo independientes. La GUI de LANIP se ejecuta
con `lanip --gui` en Windows; desde código requiere el extra `gui`.
Consulta los requisitos y límites en [LANIP-GUI.md](docs/LANIP-GUI.md).

LANCTL incluye:

- Descubrimiento ICMP, ARP y WS-Discovery, ampliable mediante plugins.
- Inventario por MAC, IP, CNF, alias, nombre, fabricante y grupos.
- Identificación de servicios mediante banners y evidencias.
- SSH, HTTPS, HTTP, Telnet, FTP, RDP, RTSP y SMB.
- Proyectos `.vlf` con inventario, configuración, auditoría y hashes.
- Historial, monitorización, incidencias y Wake-on-LAN.
- Plugins `.lcp` con permisos y runtimes declarativo, aislado o trusted.
- Exportación a tabla, JSON, CSV, HTML, XML y YAML.

## Instalación

### Windows

Instalación remota en una sola línea desde GitHub —selecciona la versión estable más
reciente publicada—:

```powershell
irm https://raw.githubusercontent.com/CctrGy/LANCTL/main/install.ps1 | iex
```

Para ejecutar remotamente el instalador conservado en la Release y fijar
exactamente `0.3.3` en una sola línea:

```powershell
& ([scriptblock]::Create((irm 'https://github.com/CctrGy/LANCTL/releases/download/v0.3.3/install.ps1'))) -Version '0.3.3'
```

Para instalar automáticamente la versión estable más reciente publicada:

```powershell
Invoke-WebRequest https://raw.githubusercontent.com/CctrGy/LANCTL/main/install.ps1 -OutFile install.ps1
.\install.ps1 -Channel stable
```

Para instalar exactamente la versión estable conservada `0.3.3`, descarga
el instalador y su suma desde esa misma Release, comprueba el script y fija la
versión al ejecutarlo:

```powershell
$version = '0.3.3'
$base = "https://github.com/CctrGy/LANCTL/releases/download/v$version"
Invoke-WebRequest "$base/install.ps1" -OutFile install.ps1
Invoke-WebRequest "$base/SHA256SUMS.txt" -OutFile SHA256SUMS.txt
$expected = ((Select-String -Path .\SHA256SUMS.txt -Pattern '  install\.ps1$').Line -split '\s+')[0]
$actual = (Get-FileHash .\install.ps1 -Algorithm SHA256).Hash.ToLowerInvariant()
if ($actual -ne $expected) { throw 'El hash SHA-256 de install.ps1 no coincide' }
.\install.ps1 -Version $version
```

Añade `-Portable` al último comando si prefieres el ZIP portable. El propio
script vuelve a verificar mediante SHA-256 el Setup o ZIP antes de instalarlo.

La distribución ofrece un Setup x64 y un ZIP portable. La instalación estándar
coloca los seis ejecutables en `C:\Program Files\LANCTL` y puede añadirlos al
`PATH`. Los datos nunca se escriben dentro de Program Files.

### Linux y Raspberry Pi OS

Instalación remota en una sola línea de la versión estable más reciente publicada:

```sh
curl --proto '=https' --tlsv1.2 -fsSL https://raw.githubusercontent.com/CctrGy/LANCTL/main/install.sh | sudo bash -s -- --channel stable
```

Para fijar exactamente `0.3.3` usando el script de esa Release:

```sh
curl --proto '=https' --tlsv1.2 -fsSL https://github.com/CctrGy/LANCTL/releases/download/v0.3.3/install.sh | sudo bash -s -- --version 0.3.3
```

Para instalar automáticamente la versión estable más reciente publicada:

```sh
curl --proto '=https' --tlsv1.2 -fsSLo install.sh \
  https://raw.githubusercontent.com/CctrGy/LANCTL/main/install.sh
sudo bash install.sh --channel stable
```

Para instalar exactamente `0.3.3` mediante el paquete DEB:

```sh
version='0.3.3'
base="https://github.com/CctrGy/LANCTL/releases/download/v${version}"
curl --proto '=https' --tlsv1.2 -fsSLo install.sh "${base}/install.sh"
curl --proto '=https' --tlsv1.2 -fsSLo SHA256SUMS.txt "${base}/SHA256SUMS.txt"
grep '  install.sh$' SHA256SUMS.txt | sha256sum --check --strict -
sudo bash install.sh --version "$version"
```

El script selecciona automáticamente `amd64` o `arm64` y verifica el paquete
antes de instalarlo. Añade `--tarball` al último comando para una instalación
portable en `/opt` que no instala el servicio de monitorización.

Se generan DEB y tarballs portables nativos para `amd64` y `arm64`.
Raspberry Pi OS debe ser de 64 bits para el artefacto ARM64. El DEB instala en
`/opt/lanctl`, enlaza los comandos en `/usr/bin` e incluye la unidad systemd.
El tarball no instala servicios.

Consulta [INSTALL.md](docs/INSTALL.md) para instalación offline, selección de
versión, modo Monitor, actualización, rollback y desinstalación.

## Inicio rápido

### Interfaces

```text
lanip --tui
lanip --tui PLUGINS
lanip --tui PROJECTS
lanip --tui SETTINGS
lanip --cli
```

`lanctl --tui` y `lanctl --cli` son los puntos de entrada generales. Dentro
del repositorio también pueden usarse `run.cmd --tui` y `run.cmd --cli`.

El TUI adapta tablas, overlays y pestañas al ancho disponible. El escaneo se
ejecuta en segundo plano, mantiene activo el teclado y puede cancelarse con
`Esc`. Los atajos visibles predeterminados son:

| Tecla | Acción |
| --- | --- |
| `F1` | Ayuda |
| `F2` | Información |
| `F3` | Ping |
| `F5` | Actualizar |
| `F7` | Plugins |
| `F9` | Proyectos |
| `F12` | Settings |
| `↑` / `↓` | Seleccionar |

También están disponibles `Ctrl+F` buscar, `Ctrl+S` guardar el proyecto,
`Ctrl+X` copiar la fila, `Ctrl+J` copiar JSON y `Ctrl+Q` cierre seguro.
Las asignaciones y su visibilidad se editan en `SETTINGS / TECLADO`.

### Descubrir e inspeccionar

```text
lanip list --fast --active
lanip list --normal
lanip list --accurate --progress
lanip scan NAS --identify --banners
lanip ping NAS --arp
lanip search NAS
```

El escaneo normal actualiza el inventario activo. Para descubrir equipos sin
abrir ni modificar un proyecto:

```text
lanip ephemeral --normal
lanip -e --fast --range 192.168.1.0/24
lanip ephemeral --ports 22,80,443 --json
```

### Consultar y exportar

```text
lanip list --where "active and group=IOT and vendor~Amazon"
lanip list --format json
lanip list --format csv --output inventario.csv
lanip call NAS --json
```

`--where` admite `and`, estados `active`/`inactive` y operadores `=`,
`!=` y `~`; las expresiones no ejecutan código.

### Editar elementos

Todas las modificaciones parten del comando raíz `element`:

```text
lanip element NAS -name HomeNAS
lanip element NAS -alias NAS -description "Almacenamiento principal"
lanip element NAS -cnf O -group ASSETS -protocol ssh
lanip element NAS delete
lanip element NAS delete --yes
```

Una cadena de opciones se valida y aplica como una transacción. Dispositivos y
grupos usan bloqueo conjunto, rollback y journal durable; cualquier journal
pendiente se recupera al abrir las bases. `GATEWAY` y `BRODCAST` están
protegidos frente a eliminación. Los estados CNF son `O`, `X`, `S`, `F`
y `-`.

### Proyectos VLF

Un proyecto nuevo se crea vacío por defecto:

```text
lanip project create Casa.vlf --name "Red de casa"
lanip project use Casa.vlf
lanip list --accurate
lanip project save
lanip project verify Casa.vlf
```

Para copiar explícitamente el inventario y los grupos activos:

```text
lanip project create Copia.vlf --clone-current
```

LANCTL impide cambiar o recargar un proyecto con cambios pendientes sin una
decisión explícita. Cada actualización crea copias de recuperación y verifica
el inventario guardado. `project update` solo actualiza el proyecto activo.
Consulta [VLF.md](docs/VLF.md) y [STORAGE.md](docs/STORAGE.md).

### SSH y credenciales de dispositivos

```text
lanip protocol NAS configure ssh --port 22
lanip credential NAS set ssh --username USUARIO
lanip ssh NAS probe
lanip ssh NAS fingerprint
lanip ssh NAS trust SHA256:HUELLA
lanip ssh NAS open
```

La contraseña se solicita mediante entrada segura. Para listar referencias sin
mostrar secretos:

```text
lanaccess list
lanip credential NAS list
```

### Acceso remoto a LANCTL

SSH y HTTPS permanecen desactivados hasta configurarlos localmente:

```text
lanip access init
lanip access configure ssh --bind 192.168.1.31 --cidr 192.168.1.0/24
lanip access user add administrador --role administrator
lanip access status
```

No existen credenciales predeterminadas. Las sesiones remotas están limitadas
al entorno LANCTL y aplican roles y permisos. Un servicio Windows en Session 0
no puede mostrar ventanas; `forced-view` devuelve ese estado y requiere un
agente interactivo. Consulta [ACCESS.md](docs/ACCESS.md).

### Plugins LCP

```text
lanip plugin verify complemento.lcp
lanip plugin install complemento.lcp
lanip plugin enable ID --grant-all
lanip plugin list
```

Los plugins quedan desactivados después de instalarse. Los trusted requieren
firma de un editor autorizado y confianza explícita. El runtime aislado impone
límites, pero no sustituye un sandbox del sistema operativo frente a código
hostil. Instala únicamente paquetes firmados y de confianza. Consulta
[LCP.md](docs/LCP.md).

## Datos y persistencia

| Entorno | Datos | Secretos |
| --- | --- | --- |
| Windows instalado | `C:\ProgramData\LANCTL` | Perfil local o raíz protegida del servicio |
| Linux interactivo | `$XDG_DATA_HOME/lanctl` | `$XDG_CONFIG_HOME/lanctl/access` |
| Servicio systemd | `/var/lib/lanctl` | `/etc/lanctl/access` |
| Portable | `data/lanctl` junto a los ejecutables | Raíz portable |

Los proyectos se guardan por defecto en la carpeta Documentos conocida por el
sistema, dentro de `LanCTL`. Los instaladores conservan proyectos,
configuración, métricas y secretos al desinstalar. Consulta
[CONFIGURATION.md](docs/CONFIGURATION.md).

## Desarrollo y validación

Requiere Python 3.10 o posterior:

```powershell
git clone https://github.com/CctrGy/LANCTL.git
cd LANCTL
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

```text
python lanctl.py /?
python lanip.py /?
python lanwire.py /?
python lanrack.py /?
python lanaccess.py /?
python lanmon.py /?
```

Validación:

```text
python -m pytest -q
python -m pytest -q -m legacy_gui
python -m ruff format --check .
python -m ruff check .
python -m bandit -q -r src -ll
python -m pip_audit . --strict
python tools/generate_error_catalog.py --check
python tools/generate_cli_reference.py --check
python -m compileall -q src tests
```

La última revisión local completó 616 pruebas principales, 18 de la GUI
congelada y 594 subpruebas. El catálogo contiene 874 puntos de error. CI no
ignora vulnerabilidades conocidas.

## Compilación

En Windows, desde el repositorio descargado, `install.cmd` compila la copia
local y abre el instalador. En PowerShell usa `./install.cmd`. También admite
`build` (solo compilar), `remote` (instalar desde GitHub) y `-DryRun` (ver el
plan sin ejecutar). Consulta [repositoryTerminal](repositoryTerminal/README.md)
para requisitos y ejemplos. No cambia la versión ni realiza Git/push.

```powershell
.\scripts\build-windows.ps1 -Version 0.3.4-alpha.8
```

```sh
./scripts/build-linux.sh 0.3.4-alpha.8
```

Los builds generan metadatos, `SHA256SUMS.txt` y verifican el conjunto final.

## Estructura

```text
src/lanctl/
├── apps/
│   ├── ip/             LANIP
│   ├── wire/           LANWIRE
│   ├── rack/           LANRACK
│   ├── access/         LANACCESS y acceso remoto
│   └── monitor/        LANMON
├── bootstrap/          Entradas de los ejecutables
├── core/               Configuración, proyectos, persistencia y plugins
├── infrastructure/     Adaptadores de plataforma y distribución
└── shared/             Recursos compartidos

tests/                  Pruebas automatizadas
docs/                   Manuales y contratos
packaging/              Windows, Debian, systemd y portable
plugins-src/            Fuentes de plugins separados
bundled/                Complementos incluidos
```

## Documentación

- [Referencia completa del CLI](docs/CLI-REFERENCE.md)
- [Manual del TUI](docs/TUI.md)
- [Instalación](docs/INSTALL.md)
- [Persistencia y recuperación](docs/STORAGE.md)
- [Acceso remoto](docs/ACCESS.md)
- [Seguridad](docs/SECURITY.md)
- [Plugins](docs/LCP.md)
- [Limitaciones conocidas](docs/KNOWN-ISSUES.md)
- [Guía para beta testers](docs/BETA-TESTING.md)

Todos los comandos admiten `-h`, `--help` y `/?`.

## Licencia

El repositorio todavía no incluye una licencia explícita. Hasta que se añada,
se mantienen todos los derechos sobre el código.

## Ayuda y referencia

Accede a **[LANCTL Reference](https://cctrgy.github.io/lanctl/reference/)** para consultar la ayuda
interactiva de launchers, comandos, grupos, proyectos, plugins, expansiones y
archivos de documentación.

## Apoya el proyecto

Si LANCTL te resulta útil, puedes seguir y apoyar su desarrollo en
[CctrGy Donations](https://cctrgy.github.io/donations.html).

Configuración CLI completa, agrupada por programa y proyecto: [guía de ajustes](docs/CLI-SETTINGS.md).

Interfaces gráficas de LANWIRE, LANRACK, LANACCESS y LANMON: [uso y funciones](docs/LAUNCHER-GUI.md).

### Cierre de emergencia en Linux

Desde este checkout, `./finish.sh` cierra las instancias LANCTL del usuario
actual y sus procesos secundarios, incluidas las ventanas Qt. Necesita
Python 3.10 o posterior y Linux con soporte pidfd (kernel 5.3 o posterior).
Envía SIGTERM, espera dos segundos y fuerza SIGKILL en los procesos restantes.
Puede perder cambios sin guardar. No requiere las dependencias de LANCTL.

```sh
./finish.sh --dry-run  # Ver qué procesos se cerrarían
./finish.sh            # Cerrar todas las instancias del usuario
```

Para disponer también de `finish` y `finish.sh` desde cualquier directorio,
ejecuta desde la raíz del checkout:

```sh
mkdir -p "$HOME/.local/bin"
printf '#!/bin/sh\nexec "%s/finish.sh" "$@"\n' "$PWD" > "$HOME/.local/bin/finish"
chmod +x "$HOME/.local/bin/finish"
ln -s "$HOME/.local/bin/finish" "$HOME/.local/bin/finish.sh"
export PATH="$HOME/.local/bin:$PATH"
```

El comando afecta también a otras copias de LANCTL del mismo usuario.
Los procesos ejecutados por otros usuarios o como servicios de root quedan
fuera de su alcance. Si mueves el checkout, vuelve a crear el lanzador personal.

### Lanzador de desarrollo en Linux

`./run.sh --gui` (o `run --gui` si has creado el comando personal) abre la GUI
en un proceso independiente, sin ocupar la terminal de origen ni abrir otra.
Requiere una sesión gráfica y `setsid`. El lanzador no genera `run.log`:
LANCTL conserva sus propios registros. La salida estándar y de error de este
arranque gráfico se descarta.

`run --tui`, `run --cli`, `run lanip --tui` y la ejecución sin argumentos
utilizan la misma terminal desde la que se invocan. La ayuda, versión y
comandos puntuales también conservan su salida en esa terminal.
Para ver directamente la salida de la GUI durante una depuración, utiliza
`run --foreground --gui`.

### Completado de `run` en Bash

El archivo `packaging/clink/lanctl.lua` corresponde a Clink en Windows.
En Bash/Linux se puede cargar el completado nativo desde la raíz del checkout:

```bash
source "$PWD/packaging/bash/run.bash"
```

Para cargarlo en futuras terminales, añade esa misma instrucción a `~/.bashrc`
con la ruta absoluta del checkout. Permite completar `run`, `run.sh` y
`./run.sh` con Tab, incluidos launchers, subcomandos, opciones y valores
con alternativas declaradas. Por ejemplo: `run lanip scan --p<Tab>` completa
`--ports`. Si no hay candidatos, se conserva el completado habitual de archivos.
El árbol se consulta en los parsers de la versión actual sin ejecutar comandos.
Los alias `-help`, `-version` y `--foreground` pertenecen al lanzador local.
