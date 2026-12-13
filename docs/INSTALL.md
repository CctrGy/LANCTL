# Instalación y actualización

GitHub Releases es el canal de distribución binaria de LANCTL. Los scripts de
instalación no compilan código: seleccionan un artefacto exacto para la versión,
SO y arquitectura, descargan `SHA256SUMS.txt` y fallan antes de instalar si la
verificación no coincide.

## Windows

Uso rápido (implica confiar en el script remoto):

```powershell
irm https://raw.githubusercontent.com/CctrGy/LANCTL/main/install.ps1 | iex
```

Método verificable recomendado:

```powershell
Invoke-WebRequest https://github.com/CctrGy/LANCTL/releases/download/vVERSION/install.ps1 -OutFile install.ps1
Invoke-WebRequest https://github.com/CctrGy/LANCTL/releases/download/vVERSION/SHA256SUMS.txt -OutFile SHA256SUMS.txt
Get-FileHash .\install.ps1 -Algorithm SHA256
# Comparar manualmente con la línea install.ps1 de SHA256SUMS.txt:
.\install.ps1 -Channel stable
```

Opciones principales: `-Channel stable|beta`, `-Version VERSION`,
`-Mode standard|monitor`, `-Portable`, `-ConfigureAccess`, `-Yes` y
`-Uninstall`. El ZIP portable no modifica PATH ni instala servicios. El setup
Inno instala en Program Files y puede añadir LANCTL al PATH. Sin un certificado
de firma configurado en GitHub Secrets, Windows mostrará editor desconocido o
SmartScreen; la verificación SHA-256 sigue siendo obligatoria.

El Setup interactivo ofrece crear la primera cuenta administrativa de acceso
remoto del servicio mediante `lanaccess remote-setup`. El asistente pide usuario,
contraseña y confirmación en su propia ventana, conserva cuentas existentes y
permite omitir el paso. No activa SSH/HTTPS ni abre puertos; consulta
[la configuración de acceso](ACCESS.md#cuenta-inicial-desde-el-instalador-de-windows).
La instalación silenciosa omite este asistente.

### Idioma del asistente, idioma de LANCTL y completado

El Setup ofrece **English** y **Español** antes de empezar. Las páginas,
componentes, tareas y mensajes propios del asistente usan el idioma elegido;
el desinstalador reutiliza el idioma de la instalación. No cambia por ello
el idioma de LANCTL: una página independiente permite elegirlo. En una
instalación nueva se propone el equivalente al idioma del asistente y, si no
está incluido, inglés.

Los idiomas del programa proceden de `bundled/languages/*.lang`, validados e
incluidos en esa versión. No se consulta ni descarga contenido durante Setup:
la lista funciona sin conexión y crece al distribuir más catálogos oficiales.
Solo se instala el idioma elegido y el respaldo inglés. Los textos todavía no
catalogados conservan su comportamiento actual; la cobertura completa de
CLI y TUI sigue en P100.

Las actualizaciones conservan el idioma y los catálogos personalizados. Para
cambiar el idioma del programa durante una actualización, selecciona el idioma
y marca **Cambiar el idioma actual del programa**. Esta operación no sustituye
una traducción personalizada que ya esté instalada y validada.

La casilla **Activar autocompletado de comandos en CMD con Clink** es
independiente del PATH. Está seleccionada inicialmente para conservar el
comportamiento de versiones anteriores; después se conserva la elección del
asistente. Solo registra la carpeta de esta distribución para el usuario
original, si Clink está disponible. Desmarcarla retira únicamente ese registro
del usuario actual, sin afectar carpetas ajenas. No instala Clink ni integra
PowerShell. La retirada desde otra cuenta sigue requiriendo certificación P48.

Ejemplo de instalación silenciosa:

```powershell
.\LANCTL-VERSION-windows-x64-setup.exe /VERYSILENT /LANG=es /PROGRAMLANG=es /TASKS="clink"
# Cambiar expresamente el idioma de una instalación existente:
.\LANCTL-VERSION-windows-x64-setup.exe /VERYSILENT /LANG=en /PROGRAMLANG=en /CHANGEPROGRAMLANG=1 /MERGETASKS="!clink"
```

`/LANG` elige el asistente y `/PROGRAMLANG` el programa. Sin
`/CHANGEPROGRAMLANG=1`, una actualización conserva la preferencia efectiva.
Los códigos no incluidos y los valores de cambio distintos de 0/1 se rechazan.
Setup comprueba el código de salida al preparar las preferencias, antes de
abrir la creación opcional de cuentas; no confirma la configuración si falla.

Estos cambios tienen pruebas de servicio y contratos del asistente. La
compilación y el recorrido visual/elevado del Setup en Windows son una
verificación adicional; el job `inno-source-check` de CI comprueba la sintaxis
del asistente con archivos inertes, que nunca se instalan ni publican.

## Linux y Raspberry Pi OS 64-bit

### Instalación por terminal

La línea `0.3.5` distribuye paquetes DEB y tarballs para CLI/TUI, sin un
asistente gráfico Linux ni dependencias Qt. Los instaladores `.run` de versiones
anteriores pertenecen a esas versiones y no se generan en esta línea.

`scripts/build-linux.sh VERSION` compila los seis launchers y genera el DEB y el
tarball de la arquitectura nativa. Para empaquetar ejecutables congelados ya
comprobados de la misma versión se usa `scripts/package-linux.sh VERSION`, que
verifica la versión de todos los launchers antes de generar los artefactos.

En las betas, el campo interno `Version` del DEB usa `0.3.5~beta.N`; los nombres
de archivo y la versión mostrada por LANCTL conservan `0.3.5-beta.N`. La tilde
permite que `0.3.5` se ordene después de sus betas conforme a la
[comparación de versiones de Debian](https://www.debian.org/doc/debian-policy/ch-controlfields.html#version).
La certificación nativa comprueba ese orden con `dpkg` antes de instalar.

Uso rápido:

```sh
curl --proto '=https' --tlsv1.2 -fsSLo install.sh https://raw.githubusercontent.com/CctrGy/LANCTL/main/install.sh
sudo bash install.sh --channel stable
```

Descarga `install.sh` y su checksum por separado para el procedimiento
verificable. Se admiten DEB nativos `amd64` y `arm64`; ARM64 se construye en un
runner ARM nativo. Cada artefacto solo se declara verificado después de probarlo
en la arquitectura real; una validación estática no equivale a esa prueba. El
tarball extraído directamente conserva sus datos en `LANCTL/data/lanctl` y
requiere una carpeta propia con permiso de escritura. El bootstrap `--tarball`
instala los binarios en `/opt/lanctl-VERSION`, crea enlaces en `/usr/local/bin`
y usa los directorios XDG de cada usuario; no instala systemd. El bootstrap
requiere `curl`, `sha256sum` y `python3`; `--uninstall` gestiona solo el DEB.
El DEB usa `/opt/lanctl`, `/usr/bin/lanctl`,
`/etc/lanctl` y `/var/lib/lanctl`, y crea un usuario `lanctl` sin shell. El modo
Monitor instala la unidad, pero no la inicia hasta que exista un proyecto activo.
La CLI ejecutada por un usuario normal guarda configuración e inventario bajo
`XDG_DATA_HOME/lanctl` (o `~/.local/share/lanctl`) y secretos bajo
`XDG_CONFIG_HOME/lanctl/access`. La unidad systemd fija `LANCTL_DATA_DIR` a
`/var/lib/lanctl` y `LANCTL_SECRET_DIR` a `/etc/lanctl/access`, evitando mezclar
datos interactivos y datos del servicio.

El DEB recomienda `iputils-ping`, `arping`, `smbclient` y `xdg-utils`. Son
integraciones opcionales: la CLI/TUI puede arrancar sin ellas, pero las técnicas
o acciones asociadas no estarán disponibles. El paquete conserva
`/var/lib/lanctl` y `/etc/lanctl` incluso durante un purge; eliminarlos requiere
una acción explícita del administrador.

## Datos, actualización y rollback

Actualizar o desinstalar conserva los proyectos y los directorios de datos y
secretos. Guarda una copia independiente de los VLF y del estado persistente
antes de cambiar de versión. Las rutas interactivas y las del servicio son
independientes; consulta `KNOWN-ISSUES.md` antes de importar datos históricos.

La migración copia datos históricos sin eliminar el origen, omite los archivos
de bloqueo y solo marca el destino como completado después de terminar. Un
conflicto conserva ambas copias y detiene la migración para su revisión.

Para volver a una versión anterior, conserva su instalador y una copia de los
datos creada por esa versión. No se garantiza que una versión anterior pueda
leer esquemas persistentes migrados por una posterior.

## Acceso remoto opcional

SSH y HTTPS siempre quedan apagados, incluso con `--mode monitor`. La opción
`--configure-access` ejecuta al final `lanctl access setup-wizard` en un terminal
local. El asistente pide credenciales mediante entrada segura, valida bind,
CIDR y puertos, genera claves/certificado y vuelve a apagar ambos servicios si
falla. En modo estándar usa datos de usuario; en modo Monitor usa el almacén de
servicio y los listeners quedan supervisados por el backend permanente.
`--yes` nunca habilita acceso remoto.

## Publicación

`.github/workflows/release.yml` ejecuta tests y validaciones, genera setup y ZIP
Windows, DEB/tarballs Linux amd64/arm64, calcula hashes sobre los artefactos
finales y publica al subir una rama `stable/VERSION` o un tag de versión.
Desde 0.3.3 los instaladores remotos seleccionan el canal estable por defecto;
el canal beta sigue disponible explícitamente. `workflow_dispatch` construye y
sube artefactos de CI sin crear una Release. La firma detached es opcional y usa
exclusivamente GitHub Secrets.
