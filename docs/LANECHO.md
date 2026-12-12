# Descubrimiento LanEcho

LANIP incorpora un cliente del protocolo `lanecho/1`. El respondedor LanEcho se
mantiene como proyecto y repositorio independientes; LANCTL no importa su código
ni necesita instalar el agente para escanear la red.

## Consultar respondedores

```text
lanip scan -echo --network 192.168.1.0/24
lanip scan -echo --target 192.168.1.25
lanip scan -echo --target ALIAS_REGISTRADO
lanip scan -echo --target AA:BB:CC:DD:EE:FF
lanip scan -echo -broadcast --network 192.168.1.0/24
lanip scan -echo -broadcast --network 192.168.1.0/24 --target oficina
lanip scan -echo --target 192.168.1.25 --echo-port 47831 --echo-timeout 1 --echo-attempts 3 --json
```

`scan -echo` sustituye la inspección TCP de `scan` por una consulta LanEcho.
Admite selector posicional o `--target`/`-target`. Una IPv4 se consulta directamente.
MAC, nombre y alias registrados se resuelven a su IP en el inventario; un nombre
o alias remoto todavía no registrado se puede buscar mediante broadcast. Una MAC
desconocida no se transmite como filtro remoto: el agente v1 no publica MAC.

Sin selector se consulta el rango autorizado. `--max-hosts` limita su tamaño.
`--interface` permite fijar la IPv4 de origen o el ID del inventario de interfaces.
`--network` explícito también limita un destino individual. Se conservan los eventos
de inicio, veto y fin de escaneo de los plugins. Un laboratorio LANLAB activo bloquea
este comando real; los escaneos simulados no generan consultas LanEcho.

Las opciones TCP `--ports`, `--all-ports` y `--banners` no se combinan con `-echo`.
Los tiempos LanEcho usan `--echo-timeout`, no el `--timeout` de conexiones TCP.
El resultado vacío es una consulta completada sin respuesta, no una prueba de
que el agente esté desinstalado.

## Fase final del escaneo L3

```text
lanip -scan --network 192.168.1.0/24
lanip list --network 192.168.1.0/24 --echo-scan --echo-unicast
lanip list --network 192.168.1.0/24 --echo-scan --echo-broadcast
lanip list --network 192.168.1.0/24 --no-echo-scan
```

`lanip -scan` es un acceso al comando `list`. Tras el descubrimiento y enriquecimiento
L3 se ejecuta la fase LanEcho, si está activada. Unicast consulta todas las IP del
rango autorizado: permite encontrar agentes aunque no contesten a ICMP o ARP.
Una respuesta añade evidencia `ECHO` y confirma presencia en ese escaneo. No cambia
el nombre, alias, MAC, CNF ni los protocolos administrados del dispositivo.

Un error de esta fase conserva los resultados L3 y el inventario, presenta un
diagnóstico y termina el listado con código 1. La cancelación se propaga. No recibir
respuestas es normal y no produce un error. Los adaptadores existentes de GUI/TUI
que ejecutan el listado comparten la configuración y el servicio.

## Listar equipos con LanEcho

```text
lanip list -echo
lanip list --echo-only --active
lanip list --where "echo and group=SERVERS"
lanip list --where "discovery=ECHO"
```

El filtro utiliza evidencia histórica: selecciona dispositivos que han respondido
alguna vez a LanEcho. No afirma que sigan ejecutándolo. La columna `discovery`
describe el escaneo actual y `detected-by` conserva los métodos históricos. El
listado mantiene su comportamiento habitual de escanear antes de presentar datos;
`--no-echo-scan` permite filtrar el historial sin hacer nuevas consultas Echo.

En la TUI, `list -echo`/`list --echo-only` filtra el inventario ya cargado y Tab
incluye la vista Echo cuando existen dispositivos con esa evidencia.
En la GUI de LANIP, el selector de estado incluye «Con detección LanEcho», con
el mismo significado histórico. Los formularios de ajustes incluyen los cinco
campos LanEcho y usan la misma validación que la CLI.

## Configuración persistente

```text
lanip settings --echo-scan ACTIVE --echo-broadcast DISABLED
lanip settings --echo-port 47831 --echo-timeout 0.5 --echo-attempts 2
lanip settings --set ip.echoScan false
lanip settings --get ip.echoBroadcast
```

Las opciones de estado aceptan `ACTIVE`/`DISABLED` sin distinguir mayúsculas y
también `on`/`off`. El catálogo común de ajustes permite editarlas desde CLI,
TUI y GUI, sujeto a las políticas del launcher y del ámbito de programa.

| Ruta | Predeterminado | Validación |
| --- | --- | --- |
| `ip.echoScan` | `true` | Booleano |
| `ip.echoBroadcast` | `false` | Booleano |
| `ip.echoPort` | `47831` | Entero 1-65535 |
| `ip.echoTimeout` | `0.5` | Número finito 0.1-10 segundos por ronda |
| `ip.echoAttempts` | `2` | Entero 1-5 |

Las claves nuevas son aditivas en el esquema de configuración v2; los documentos
anteriores reciben sus valores por defecto. Los argumentos de escaneo prevalecen
para esa ejecución y no guardan preferencias.

## Escaneo completo

```text
lanctl --deep-scan --network 192.168.1.0/24 --echo-scan --echo-unicast
lanctl --deep-scan --network 192.168.1.0/24 --echo-broadcast --echo-timeout 1 --echo-attempts 3
lanctl --deep-scan --network 192.168.1.0/24 --no-echo-scan
```

Comparte la configuración persistente y todos los argumentos de fase Echo. Cada
red termina su descubrimiento L3 con esta consulta. El informe JSON añade `echo`
con las opciones efectivas y, en cada dispositivo, `echo` con la respuesta actual
o `null`. Los fallos Echo se incorporan a `issues` y dejan el informe parcial.
Se conserva el esquema de informe v1: estos campos son extensiones aditivas.
El escaneo completo conserva su comportamiento de generar informe sin actualizar
el inventario de LANIP.

## Alcance del protocolo

UDP IPv4, puerto provisional configurable 47831. Solicitud JSON UTF-8:

```json
{"protocol":"lanecho/1","type":"discover","request_id":"nonce-aleatorio","target":"*"}
```

Respuesta esperada:

```json
{"protocol":"lanecho/1","type":"response","request_id":"nonce-aleatorio","name":"PC-01","alias":"oficina","description":"Puesto de administración","version":"0.2.0","os":"Windows"}
```

Se valida el protocolo, tipo, identificador de solicitud, puerto/IP de origen,
alcance, campos acotados y caracteres imprimibles. Se deduplica por IP. Las consultas
directas se agrupan en ventanas de hasta 64 hosts; se reintentan los que no han
respondido, con cancelación y espera acotada. Los errores reales de socket no se
convierten en ausencia de agentes.

Broadcast requiere una única interfaz local cuya red coincida exactamente con el
CIDR solicitado, con prefijo menor que /31. Se fija su dirección de origen. No se
usa `255.255.255.255` como alternativa ni se atraviesan routers o VLAN. Los rangos
remotos o subrangos de una interfaz se consultan por unicast. El firewall del
agente debe permitir UDP en el puerto configurado.

El nonce correlaciona respuestas; no autentica al equipo. Los datos se consideran
declaraciones del respondedor. No se ejecutan órdenes ni se instalan agentes.
La evidencia histórica utiliza `discoveryMethods` ya existente, sin introducir
otro formato de almacenamiento ni un identificador remoto de confianza.

## Identidad configurada desde el propio equipo

LanEcho 0.2.0 permite guardar `-name`, `-alias` y `-description` en un perfil local
del usuario. Cada comando guarda y termina; sin argumentos, el agente responde
con ese perfil. `--serve` permite guardar y arrancar en la misma orden, y
`--show-config` consulta los datos locales. Los cambios se recogen también en un
agente que ya esté abierto con la misma ruta de perfil.

`description` es un campo opcional de `lanecho/1`: los respondedores antiguos
siguen siendo válidos. LANCTL valida hasta 512 caracteres imprimibles y lo muestra
en `scan -echo` (texto y JSON) y en los datos Echo del informe profundo.

Estos datos son declaraciones públicas, no instrucciones para cambiar el
inventario central. Se conservan nombre, alias y descripción administrados en
LANCTL, así como CNF, grupos, protocolos y credenciales. Configurar el agente no
cambia el hostname del sistema ni crea un canal de administración por UDP.
