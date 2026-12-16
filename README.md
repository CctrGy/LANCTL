# LANCTL

**Descubre, inventaría y administra tu red LAN desde el terminal.**

Suite de seis aplicaciones CLI/TUI para Windows, Linux y Raspberry Pi OS:
inventario IP/MAC, cableado, racks, credenciales y monitorización, con proyectos
VLF y plugins LCP.

[Instalación](#instalación) · [Inicio rápido](#inicio-rápido) ·
[Documentación](#documentación) · [Desarrollo](#desarrollo-y-validación) ·
[Releases](https://github.com/CctrGy/LANCTL/releases)

| Web del proyecto | Referencia técnica | Plugins oficiales |
| --- | --- | --- |
| [Presentación y descargas](https://cctrgy.github.io/lanctl/) | [Comandos, opciones y guías](https://cctrgy.github.io/lanctl/reference) | [Versiones, compatibilidad y fuentes](https://cctrgy.github.io/lanctl/plugins.html) |

> **Estado del checkout: `0.3.5-beta.8`, en desarrollo.** La suite actual utiliza
> CLI, consola y TUI. Para instalar una versión publicada, consulta Releases;
> para probar este código, sigue [Desarrollo y validación](#desarrollo-y-validación).
> El seguimiento está en [Estabilización 0.3.5](docs/STABILIZATION-0.3.5.md).

La [release estable publicada `v0.3.5`](https://github.com/CctrGy/LANCTL/releases/tag/v0.3.5)
es una entrega anterior. Este checkout identifica un candidato posterior de
trabajo, `0.3.5-beta.8`, pendiente de validación final; no sustituye sus paquetes.
Por el orden de versiones, `0.3.5-beta.N` es anterior a `0.3.5` estable: no se
selecciona como una actualización superior del canal estable.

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

## Qué puedes hacer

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

Los comandos de esta sección descargan Releases publicadas; no instalan los cambios
locales de esta revisión CLI/TUI. Los ejemplos fijados a `0.3.3` corresponden a
una versión histórica anterior a la retirada de las GUI. Para ejecutar el código
actual, sigue [Desarrollo y validación](#desarrollo-y-validación) o compílalo según
[Compilación](#compilación).

### Windows

Instalación remota en una sola línea desde GitHub —selecciona la versión estable más
reciente publicada—:

```powershell
irm https://raw.githubusercontent.com/CctrGy/LANCTL/main/install.ps1 | iex
```

<details>
<summary>Windows: alternativas de instalación y versión histórica 0.3.3</summary>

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

</details>

La distribución ofrece un Setup x64 y un ZIP portable. La instalación estándar
coloca los seis ejecutables en `C:\Program Files\LANCTL` y puede añadirlos al
`PATH`. Los datos nunca se escriben dentro de Program Files.

### Linux y Raspberry Pi OS

Instalación remota en una sola línea de la versión estable más reciente publicada:

```sh
curl --proto '=https' --tlsv1.2 -fsSL https://raw.githubusercontent.com/CctrGy/LANCTL/main/install.sh | sudo bash -s -- --channel stable
```

<details>
<summary>Linux: alternativas de instalación y versión histórica 0.3.3</summary>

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

</details>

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

`lanctl --tui` abre el panel de aplicaciones y `lanctl --cli` la consola raíz.
Para acceder directamente al inventario usa `lanip --tui` o `lanip --cli`.
Dentro del repositorio también pueden usarse `run.cmd --tui` y `run.cmd --cli`.

`lanctl --git` muestra el repositorio, versión, rama, commit y estado de cambios
de la copia ejecutada. En una distribución compilada utiliza la procedencia
capturada durante la compilación, sin necesitar Git instalado; si esos datos
no están disponibles, lo indica expresamente.

Las opciones `--git`, `--github`, `--web` y `--reference` son complementarias
de gestión e información. Pueden combinarse entre sí o con un modo de ejecución,
por ejemplo `lanctl --git --tui` o `lanctl --web --github`. Si se utilizan solas,
terminan después de mostrar la información o abrir los enlaces. Las opciones
de la suite se escriben antes del launcher: `lanctl --git lanip --version`.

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

Para consultar agentes LanEcho o generar un informe de descubrimiento profundo:

```text
lanip scan -echo --network 192.168.1.0/24
lanctl --deep-scan --network 192.168.1.0/24 --output topology.json
```

LanEcho requiere agentes respondedores en los equipos consultados. Sin switches
declarados, el descubrimiento profundo solo recopila hosts y devuelve cobertura
parcial; no reconstruye el cableado físico. Consulta [LANECHO.md](docs/LANECHO.md)
y [DEEP-SCAN.md](docs/DEEP-SCAN.md) para alcance, credenciales y límites.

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

## Guías de uso

<details>
<summary>Editar elementos</summary>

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

</details>

<details>
<summary>Proyectos VLF</summary>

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

</details>

<details>
<summary>SSH y credenciales de dispositivos</summary>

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

</details>

<details>
<summary>Acceso remoto a LANCTL</summary>

### Acceso remoto a LANCTL

SSH y HTTPS permanecen desactivados hasta configurarlos localmente:

```text
lanip access init
lanip access configure ssh --bind 192.168.1.31 --cidr 192.168.1.0/24
lanip access user add administrador --role administrator
lanip access status
```

No existen credenciales predeterminadas. Las sesiones remotas están limitadas
al entorno LANCTL y aplican roles y permisos. El acceso remoto y sus servicios
son independientes de las interfaces gráficas retiradas. Consulta
[ACCESS.md](docs/ACCESS.md) para los comandos y las políticas de acceso.

</details>

<details>
<summary>Plugins LCP</summary>

### Plugins LCP

Gestión online desde el comando principal (también admite `lanctl plugin` y
`lanctl plugins`):

```text
lanctl -plugins
lanctl -plugins official
lanctl -plugin install https://github.com/CctrGy/LANCTL.plugin-network.wol
lanctl -plugin install https://github.com/autor/LANCTL.plugin-categoria.nombre --ref v1.0.0
lanctl -plugins search
lanctl -plugins search discovery --page 1 --limit 20
lanctl -plugins import CctrGy/LANCTL.plugin-network.wol
lanctl -plugins import https://github.com/autor/LANCTL.plugin-categoria.nombre --tag v1.0.0
lanctl -plugins list
lanctl -plugins updates
lanctl -plugins updates lanctl.network.wol
lanctl -plugins source lanctl.network.wol https://github.com/CctrGy/LANCTL.plugin-network.wol
```

`official` ofrece los enlaces de los seis repositorios oficiales, incluso sin
conexión. `search` consulta la API pública de GitHub y filtra nombres con la
estructura `LANCTL.plugin-<categoría>.<nombre>`; excluye forks y repositorios
archivados. Los resultados incluyen autor, enlace y distinción oficial/comunidad.
La paginación corresponde a los candidatos de GitHub antes del filtro de nombres;
una página puede tener menos resultados o estar vacía. La búsqueda depende de la
indexación de GitHub y está sujeta a sus límites de consultas.

`import` descarga el archivo `.lcp` de la última release estable publicada, o de
la versión indicada por `--tag`. Si hay varios `.lcp`, se requiere
`--asset nombre.lcp`. El repositorio debe publicar ese paquete como asset de una
release: no se ejecutan scripts de construcción ni se instala código desde ramas.
Se comprueban tamaño, SHA-256 de GitHub cuando está disponible, integridad del LCP,
firma cuando existe e identidad del manifiesto: `LANCTL.plugin-network.wol`
corresponde a `lanctl.network.wol`.

`lanctl -plugin install URL` instala directamente desde el código fuente de un
repositorio público de GitHub, sin necesitar una release ni Git instalado. Resuelve
la rama principal (o `--ref RAMA_TAG_COMMIT`) a un commit concreto, descarga ese
ZIP y convierte el contenido instalable a `.lcp`. Después verifica el paquete y
lo instala desactivado. No ejecuta scripts del repositorio ni instala dependencias.
`install ARCHIVO.lcp` conserva la instalación local habitual. `-plugin`, `-plugins`
y `plugin` acceden al mismo gestor.

La [plantilla de repositorio](templates/plugin-repository/README.md) lista para
copiar separa el contenido instalable de las herramientas de desarrollo:

```text
LANCTL.plugin-categoria.nombre/
├── plugin/
│   ├── plugin.info
│   ├── main.exec
│   ├── api/
│   ├── assets/           # Opcional
│   ├── config/           # Opcional
│   └── lib/              # Opcional: módulos del plugin
├── tests/
├── tools/build.py
├── dist/                 # Generado; ignorado por Git
└── README.md
```

También se admiten los repositorios actuales con `plugin.info` en la raíz. Solo
se empaquetan `plugin.info`, `main.exec`, `README.md`, `LICENSE`, `LICENSE.txt` y
las carpetas `api`, `assets`, `config` y `lib` del contenido instalable. Si hay
manifiestos tanto en la raíz como en `plugin/`, se rechaza la ambigüedad. Se
rechazan enlaces simbólicos, rutas inseguras y archivos que superen los límites
del formato LCP. No se incluyen archivos ocultos, claves `.pem`/`.key`, cachés ni
las herramientas de la raíz. El punto de entrada debe estar en el contenido
instalable; para módulos adicionales utiliza `lib/`.

La conversión local genera un paquete **sin firma**. Un plugin `trusted` necesita
un `.lcp` firmado por su autor para activarse: utiliza `import URL` para obtener
ese paquete de una release. La etiqueta oficial no sustituye la firma.

La etiqueta oficial exige coincidencia con uno de los seis repositorios concretos
de CctrGy incluidos en LANCTL; no significa que la firma del paquete sea de un
editor de confianza. Todos los paquetes importados se instalan desactivados y
usan los mismos controles de permisos y confianza que la instalación local.

Las instalaciones guardan sus metadatos en `plugins.json`, junto a
`plugins.registry` en el directorio de datos de LANCTL. Las importaciones de
GitHub incluyen su origen; las instalaciones locales tienen `url: null`.
Ejemplo abreviado de una entrada:

```json
{
  "schemaVersion": 1,
  "plugins": {
    "lanctl.network.wol": {
      "url": "https://github.com/CctrGy/LANCTL.plugin-network.wol",
      "name": "Wake-on-LAN",
      "installedVersion": "1.0.0",
      "author": "LANCTL",
      "repositoryOwner": "CctrGy",
      "official": true,
      "runtime": "trusted",
      "lanctl": {"minimumVersion": "0.3.0", "maximumVersion": "*"},
      "installedAt": null,
      "lastInstalledAt": null
    }
  }
}
```

`lanctl -plugins metadata` sincroniza y muestra el inventario completo, e incorpora
los plugins antiguos sin perder sus URL. `info ID` actualiza y muestra la entrada
del plugin. Nombre, versión instalada, autor, descripción, runtime, capacidades,
permisos solicitados y dependencias se obtienen del manifiesto instalado. También
se guardan compatibilidad con LANCTL, ruta local, checksum y firma observados por
el gestor. `author` identifica al autor declarado en el manifiesto;
`repositoryOwner` identifica al propietario del repositorio. `official` depende
de la lista de repositorios oficiales, no del nombre declarado por el plugin.

`installedAt` conserva la primera instalación registrada y `lastInstalledAt` la
última instalación o sustitución. Son fechas ISO 8601 en UTC; quedan en `null`
para instalaciones antiguas cuya fecha se desconoce. `updates` añade
`lastCheckedAt`, `latestVersion`, `updateStatus` y `lastCheckError`. Esta caché se
invalida cuando cambia el origen, la versión instalada o se reinstala el paquete.

Las instalaciones desde fuentes añaden `sourceCommit` (SHA descargado) y
`sourceRef` (rama, tag o commit solicitado; `HEAD` para la rama principal).
En estos casos, `updates` comprueba esa referencia y muestra `source_changed`
si apunta a otro commit, aunque el autor no haya cambiado la versión del
manifiesto; guarda el SHA observado en `latestCommit`. Esto no instala cambios
ni afirma que exista una nueva versión semántica. Para paquetes importados de
releases, la comparación de versiones mantiene el comportamiento habitual.

Estos datos son informativos: editar `installedVersion` no cambia la versión
instalada y una sincronización la restaura desde el manifiesto. Los permisos
concedidos, el estado activo y la confianza siguen exclusivamente en
`plugins.registry`; no se conceden permisos desde `plugins.json`.

`source` permite asociar el origen de un plugin ya instalado. `info` muestra ese
origen. `updates` consulta la última release estable de cada origen y compara su
tag semántico (`v1.2.3` o `1.2.3`) con la versión instalada. Informa de versiones
nuevas, plugins sin origen, releases sin `.lcp`, versiones no comparables y errores
de conexión por separado; no descarga ni instala actualizaciones. Una actualización
anunciada se verifica al importarla. La instalación local elimina el origen
anterior y la desinstalación borra su entrada.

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

</details>

## Documentación

- **Consultar comandos:** [LANCTL Reference](https://cctrgy.github.io/lanctl/reference),
  con búsqueda, sintaxis, opciones y ejemplos; también disponible en
  [el repositorio](reference/index.html).
- **Configurar la suite:** [ajustes por programa y proyecto](docs/CLI-SETTINGS.md).

La referencia y la web pública son recursos informativos. La presentación en
Victor.dev se prepara en `.web/`; modificar esa carpeta no publica la web.


- [Referencia completa del CLI](docs/CLI-REFERENCE.md)
- [Manual del TUI](docs/TUI.md)
- [Interfaces de los seis launchers](docs/LAUNCHER-INTERFACES.md)
- [Descubrimiento LanEcho](docs/LANECHO.md)
- [Descubrimiento profundo](docs/DEEP-SCAN.md)
- [Instalación](docs/INSTALL.md)
- [Persistencia y recuperación](docs/STORAGE.md)
- [Acceso remoto](docs/ACCESS.md)
- [Seguridad](docs/SECURITY.md)
- [Plugins](docs/LCP.md)
- [Limitaciones conocidas](docs/KNOWN-ISSUES.md)
- [Guía para beta testers](docs/BETA-TESTING.md)

Todos los comandos admiten `-h`, `--help` y `/?`.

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

Las comprobaciones de fuente, CI y paquetes se registran por revisión y
plataforma. Las aprobaciones parciales de integración no certifican los binarios
de este candidato. Consulta el [estado y los límites de validación](docs/STABILIZATION-0.3.5.md#candidato-local-035-beta8--16122026)
y las [limitaciones conocidas](docs/KNOWN-ISSUES.md) antes de evaluar una entrega.

Requiere Python 3.10 o posterior:

```powershell
git clone https://github.com/CctrGy/LANCTL.git
cd LANCTL
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

En Linux utiliza `python3 -m venv .venv` y `source .venv/bin/activate` para
crear y activar el entorno. Esta revisión no requiere PyWebView, Qt ni WebView2
para ejecutar CLI/TUI.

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
python -m ruff format --check .
python -m ruff check .
python -m bandit -q -r src -ll
python -m pip_audit . --strict
python tools/generate_error_catalog.py --check
python tools/generate_cli_reference.py --check
python -m compileall -q src tests
```

La integración de desarrollo con ProjectDock está documentada en
[Gestión del repositorio con ProjectDock](repositoryTerminal/projectdock/README.md).

Las normas de ramas, compatibilidad, errores, distribución del código y
publicación de instaladores están centralizadas en
[`docs/DEVELOPMENT-RULES.md`](docs/DEVELOPMENT-RULES.md).
La [lista de verificaciones de desarrollo](docs/DEVELOPMENT-CHECKLIST.md) detalla
qué implementar y comprobar al crear o modificar código, incluidos idiomas,
errores, datos, interfaces y pruebas.
Las herramientas externas de análisis y arquitectura se explican en
[`docs/DEVELOPMENT-TOOLS.md`](docs/DEVELOPMENT-TOOLS.md).

## Compilación

En Windows, desde el repositorio descargado, `install.cmd` compila la copia
local y abre el instalador. En PowerShell usa `./install.cmd`. También admite
`build` (solo compilar), `remote` (instalar desde GitHub) y `-DryRun` (ver el
plan sin ejecutar). Consulta [repositoryTerminal](repositoryTerminal/README.md)
para requisitos y ejemplos. No cambia la versión ni realiza Git/push.

```powershell
.\scripts\build-windows.ps1 -Version 0.3.5-beta.8
```

```sh
./scripts/build-linux.sh 0.3.5-beta.8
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
bundled/                Complementos incluidos
```

## Utilidades de desarrollo

<details>
<summary>Cierre de emergencia en Linux</summary>

### Cierre de emergencia en Linux

Desde este checkout, `./finish.sh` cierra las instancias LANCTL del usuario
actual y sus procesos secundarios. Necesita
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

</details>

<details>
<summary>Completado de run en Bash</summary>

### Completado de `run` en Bash

El archivo `packaging/clink/lanctl.lua` corresponde a Clink en Windows.
En Bash/Linux se puede cargar el completado nativo desde la raíz del checkout:

```bash
source "$PWD/packaging/bash/run.bash"
```

Este checkout no incluye `run.sh`: el completado no crea ese lanzador. Para ejecutar
la suite desde el código fuente utiliza `python3 lanctl.py` con sus argumentos,
o los comandos instalados en el entorno virtual.

Para cargar el completado en futuras terminales, añade esa misma instrucción a `~/.bashrc`
con la ruta absoluta del checkout. Permite completar `run`, `run.sh` y
`./run.sh` con Tab, incluidos launchers, subcomandos, opciones y valores
con alternativas declaradas. Por ejemplo: `run lanip scan --p<Tab>` completa
`--ports`. Si no hay candidatos, se conserva el completado habitual de archivos.
El árbol se consulta en los parsers de la versión actual sin ejecutar comandos.

</details>

## Versión en desarrollo: 0.3.5-beta.8

Esta revisión está centrada en la línea de comandos (CLI) y las interfaces de
terminal (TUI). Las interfaces gráficas de escritorio y de administración web han sido
retiradas. Se conservan los servicios del backend y los flujos de datos
compartidos entre aplicaciones.

La estabilización continúa con el candidato `0.3.5-beta.8`. Las revisiones
siguientes y la futura versión estable se decidirán tras revisar sus fuentes y
verificaciones; la release `v0.3.5` existente conserva su identidad. Este README
describe el checkout actual, no una nueva release estable. El seguimiento está en [Estabilización 0.3.5](docs/STABILIZATION-0.3.5.md). Los instaladores de versiones anteriores conservan las funciones
que tenían al publicarse. El punto de referencia anterior a esta retirada quedó
publicado como `0.3.4-alpha.8` en el commit [`cbfecaa`](https://github.com/CctrGy/LANCTL/commit/cbfecaa11d8b5bb230929d174e47b700e363e841).

Interfaces de los seis launchers: [CLI y TUI](docs/LAUNCHER-INTERFACES.md).

Descubrimiento opcional de agentes: [LanEcho: escaneo, filtros y configuración](docs/LANECHO.md).
El respondedor LanEcho es un programa independiente; LANCTL incluye el cliente
del protocolo para consultar sus agentes.

La [LANCTL Reference](reference/index.html) ofrece un índice web con búsqueda,
sintaxis, opciones y ejemplos de todos los launchers y comandos, además de
proyectos VLF, plugins LCP y el catálogo de documentación. Es documentación
consultable en el navegador; no es una interfaz de administración del programa.

<details>
<summary>Cambios de esta revisión y antecedentes</summary>

### Cambios de esta revisión

- Retirada de las GUI y adaptación de entradas, configuración y empaquetado a CLI/TUI.
- Cliente LanEcho para descubrimiento opcional de agentes y filtros de inventario.
- Descubrimiento profundo con informes JSON de hosts y switches declarados.
- Conservación de proyectos VLF, credenciales, plugins, monitorización y coordinación
  mediante los servicios compartidos del backend.

### Antecedentes: 0.3.3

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

</details>

## Licencia

El repositorio todavía no incluye una licencia explícita. Hasta que se añada,
se mantienen todos los derechos sobre el código.

## Apoya el proyecto

Si LANCTL te resulta útil, puedes seguir y apoyar su desarrollo en
[CctrGy Donations](https://cctrgy.github.io/donations.html).
