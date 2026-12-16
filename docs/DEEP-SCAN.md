# Descubrimiento profundo

`lanctl --deep-scan` explora por defecto solo las redes IPv4 de las interfaces
locales, con un máximo total de 1024 hosts. `--network CIDR` es la selección
explícita, repetible y no persistente para incluir también subredes enrutadas:

```console
lanctl --deep-scan --network 192.168.10.0/24 --switch 192.168.10.2=cisco_ios --output topology.json
```

Se pueden repetir `--network` y `--switch`. Los drivers iniciales son `cisco_ios`,
`cisco_nxos` y `arista_eos`; los comandos no disponibles o sin plantilla TextFSM
se identifican como cobertura incompleta. Requiere Netmiko y sus plantillas NTC.

## Expansión opt-in de prefijos observados

El modo predeterminado no amplía destinos. Para habilitar una planificación
acotada de rutas conectadas se requieren **ambas** opciones nuevas, además de
semillas y switches explícitos:

```console
lanctl --deep-scan --network 192.0.2.1/32 --switch 192.0.2.1=cisco_nxos --discover-networks --allow-discovered-network 198.51.100.0/24 --max-hosts 256
```

`--allow-discovered-network` es repetible y no crea destinos por sí misma. Exige
CIDR IPv4 canónico sin hostbits, máscara decimal alternativa ni `/0` (tampoco
una unión equivalente a `/0`). Sin `--discover-networks`, usar esa allowlist es
un error. Con el modo activo se exige `--network` y `--switch`; se rechazan
opciones incompletas antes de configurar la operación o consultar equipos.

Solo se consideran prefijos conectados con VRF observada literalmente `default`
y cubiertos **completamente** por la unión de la allowlist. No se recortan rutas
parcialmente permitidas. Una VRF vacía/desconocida, con otro nombre o casing no
se convierte a `default`: en particular, IOS puede dejar la VRF global vacía.
El cliente usa su tabla de rutas actual; el nombre remoto no demuestra que dos
routers compartan dominio ni que el destino sea accesible. No se modifican
rutas/VRF/ACL del host o del equipo ni se eluden permisos.

Por política de esta opción se excluyen candidatos que solapen `0.0.0.0/8`,
`127.0.0.0/8`, `169.254.0.0/16`, `224.0.0.0/4` o `240.0.0.0/4`. No es una lista
universal de rangos especiales; las semillas manuales conservan su semántica.
No se deduce autorización de que un rango sea privado ni se prohíbe uno público
que el operador haya incluido expresamente.

En este modo cada switch semilla se consulta una vez **antes** de las sondas.
Después se planifica la unión completa de semillas y candidatos aceptados y se
comprueba el límite global antes de crear cualquier `LanScanner`. Si se supera,
las consultas de lectura ya habrán ocurrido, pero no se emite un escaneo parcial
ni se recorta al presupuesto. No se siguen nuevos switches ni se repiten sus
consultas. Se refresca la cobertura NIC antes de sondear; si falla o cambia,
se registra la incidencia y se usa L3 conservador, sin ARP basado en datos viejos.

Se utiliza el mismo colapso CIDR que al pasar redes explícitas. El conteo de hosts
y las direcciones network/broadcast se calculan sobre la unión final: dos `/30`
adyacentes pueden convertirse en un `/29` de seis hosts; `/31` y `/32` mantienen
la semántica del motor sobre el prefijo resultante. No se conservan fronteras de
host de cada argumento antes del colapso. Este conteo ocurre antes de sondear.

Solo el modo activo añade `seed_scope` y `discovery_plan`; `scope` y `scan_modes`
describen los destinos finales reales. El plan conserva allowlist, contexto del
cliente, procedencia de aceptadas/excluidas, `host_count`, estado y `expanded`.
Este último indica que el alcance efectivo cambió, no que exista una observación
ya contenida en las semillas. La evidencia `route_observations.expands_scope`
sigue en `false`: la autoridad reside en las opciones y el plan validado.

Contexto no admitido o evidencia inválida se señalan como planificación parcial;
filtrar rutas no conectadas, fuera de allowlist o rangos especiales es política,
no un fallo operativo. Una tabla genuinamente vacía puede completar con cero
destinos añadidos. Incidencias del collector permanecen visibles; cancelación
devuelve 130 y opciones/presupuesto inválidos devuelven 2 sin sondas.

## Secuencia predeterminada

1. Validar redes, número de hosts y switches antes de emitir sondas.
2. Ejecutar ARP/ICMP solo si todo el destino está cubierto por redes de interfaces
   directamente conectadas. Los demás CIDR usan ICMP y LanEcho unicast si está
   habilitado, conservando hosts sin MAC y sin utilizar caché ARP, multicast,
   broadcast LanEcho ni filas estructurales inventadas de gateway/broadcast.
3. Consultar cada switch declarado aunque no responda ICMP. Utilizar exclusivamente
   su credencial SSH vinculada en el inventario y validar su clave en known_hosts.
   No se prueban contraseñas alternativas ni se eleva a modo enable.
4. Leer LLDP/CDP, interfaces, VLAN, FDB, ARP, rutas, agregaciones y STP.
   Las tablas no soportadas quedan registradas y no impiden consultar las demás.
5. Crear adyacencias anunciadas con ambos puertos; separar observaciones de
   aprendizaje MAC y candidatos IP obtenidos de ARP. Conservar tablas L3 para revisión.
6. Emitir JSON con fechas UTC, alcance, evidencia, incidencias y cobertura.

Sin el opt-in anterior no se amplía el alcance siguiendo rutas o vecinos. No se descubren automáticamente
credenciales ni drivers de switches. Las credenciales se configuran previamente
con LANACCESS; nunca se incluyen contraseñas en argumentos o informes.

Sin `--network` no se habilita el escaneo de subredes enrutadas. Una selección que
mezcla parte local y parte enrutada se trata conservadoramente como L3 completa.
Si falla el inventario de interfaces, los CIDR explícitos continúan solo por L3 y
registran cobertura parcial; el alcance implícito falla sin emitir sondas. Si las
interfaces cambian tras seleccionar el alcance implícito, se vuelve a validar.
`scan_modes` declara por red `link_local` y `echo_broadcast` efectivos. Esta
clasificación no deduce VLAN ni demuestra rutas o permisos; se necesitan rutas y
ACL existentes. No se salta ninguna política de red.

## Interpretación

`topology.links` representa adyacencias LLDP/CDP anunciadas, no cableado certificado.
`topology.forwarding` representa MAC alcanzables por puertos, posiblemente a través
de trunks, AP, teléfonos o switches intermedios. No confirma conexión directa.
Las IP de ARP son candidatos: pueden existir VRF, direcciones duplicadas o datos antiguos.
Los nombres e IP de vecinos se conservan como identidades anunciadas; no se fusionan
automáticamente ni se deduplican enlaces recíprocos sin identidad estable.

No se pueden obtener paneles, rosetas, recorrido del cable, racks o switches pasivos
solamente de estas tablas. El informe no modifica el inventario físico existente.
Sin switches declarados se obtiene descubrimiento de hosts y estado parcial.

Códigos de salida: 0 recopilación completada; 1 parcial; 2 alcance, ejecución o
escritura inválida; 130 cancelación mediante Ctrl+C.
`--timeout` limita cada conexión/consulta; no es un plazo global. La ejecución puede
requerir hasta nueve consultas por switch, además del descubrimiento de hosts.
La API del servicio admite `progress` para solicitar cancelación; no empieza la
siguiente red/consulta. Las sondas ya iniciadas y la consulta SSH actual quedan
sujetas a sus tiempos límite, no se afirma terminación instantánea de E/S. Una
cancelación `InterruptedError` se propaga hasta el mismo código 130 del CLI.
Los switches deben ser hosts del CIDR autorizado, no su dirección de red o
broadcast (salvo la semántica de `/31` y `/32`), y comparten el límite de alcance.

## Estructura revisada

- `core/deep_scan.py`: adaptador CLI compatible, parser común, presentación JSON
  y contención final de errores. No implementa inferencia ni consultas SSH.
- `apps/ip/infrastructure/services/deep_scan.py`: validación del alcance,
  orquestación, credenciales vinculadas y persistencia atómica. Devuelve informe
  y código de salida; no escribe en la consola.
- `apps/ip/infrastructure/services/deep_scan_switch.py`: adaptador Netmiko,
  comandos de lectura y conservación de resultados parciales por equipo/tabla.
  NX-OS y EOS usan `show port-channel summary` para agregaciones.
- `apps/ip/domain/topology.py`: inferencia pura, sin accesos a red ni archivos.
- `core/deep_scan_errors.py`: eventos del gestor central de errores, con códigos
  literales para que el generador del catálogo los detecte.

La autodetección consume `network` del contrato público de `ipv4_interfaces()`;
`prefixLength` es su campo de prefijo normalizado, y `prefix` solo existe en los
datos internos sin normalizar de ciertos sistemas. Las redes repetidas o solapadas
se consolidan antes de contar hosts y emitir sondas. Una IP de switch no puede
declararse con drivers contradictorios.

## Diagnóstico integrado

Cada incidencia incluye `errorId`, `code`, `origin`, `level`, `message` y contexto
seguro en el JSON y se envía al gestor central, sujeto al umbral de registro.
Los errores fatales van a stderr; stdout se reserva para el informe JSON.
No se registran mensajes crudos de excepciones SSH ni credenciales: se conserva
el tipo de excepción, la fase y el equipo/tabla/red afectados.

Los códigos estables catalogados en `errorList.txt` son:

| Código `DEEP_SCAN.*` | Nivel | Situación |
| --- | --- | --- |
| `ARGUMENTS` | 33 | Parser y límites numéricos |
| `SCOPE` | 33 | CIDR, alcance, driver o límite de hosts |
| `INTERFACES` | 43 | Inventario de interfaces no disponible o inválido |
| `CONFIGURATION` | 43 | Configuración o almacenes no inicializables |
| `NETWORK` | 46 | Fallo de descubrimiento en una red |
| `CREDENTIAL` | 44 | Credencial SSH ausente, inválida o mal vinculada |
| `DEPENDENCY` | 42 | Dependencia SSH no disponible |
| `CONNECTION` | 46 | Fallo de apertura o cierre SSH |
| `TABLE` | 37 | Comando o plantilla no disponible, o consulta fallida |
| `NEIGHBOR` | 35 | Anuncio sin identidad o puertos suficientes |
| `COVERAGE` | 32 | Ningún switch gestionable seleccionado |
| `OUTPUT` | 43 | Escritura del informe fallida |
| `UNEXPECTED` | 49 | Contención de un fallo imprevisto |
| `CANCELLED` | 21 | Cancelación del usuario |

Un fallo de red no impide explorar las demás. Un fallo de consulta o cierre SSH
conserva las tablas obtenidas. Si falla la escritura del archivo, se entrega el
informe con la incidencia por stdout y se devuelve 2.

## Límites de la revisión

### Observaciones informativas de rutas conectadas

El campo aditivo `route_observations` normaliza evidencia de la tabla `routes`
ya consultada. `expands_scope` es siempre `false`: ninguna observación añade
destinos, consultas, sondas, permisos o cambia el límite de hosts. El estado y
código de salida siguen representando las operaciones existentes; `excluded`
describe evidencia no normalizada, no un nuevo fallo operativo.

Se admiten los schemas contrastados de IOS (`C`/`nexthop_if`), NX-OS
(`direct`/`nexthop_if`, con nexthop IP válido permitido) y EOS
(`C`/`directly`/listas `next_hop=connected` e `interface` coherentes). No se
aceptan marcas contradictorias, rutas aprendidas/locales ni un siguiente salto
en otro dominio VRF. Las plantillas offline de ntc-templates 9.4.1 prueban esos
schemas; no certifican cada versión OEM o permiso físico.

Los prefijos requieren `network` IPv4 canónica y `prefix_length` decimal
canónico de 0 a 32; `/0` se excluye, y no se infieren máscaras ni hostbits.
Una VRF vacía/ausente/null sigue siendo `null`, diferente de `default` y de
cualquier nombre, respetando mayúsculas. Gramática finita de VRF:
`[A-Za-z0-9_.:-]{1,64}`; interfaz: `[A-Za-z0-9][A-Za-z0-9_.:/-]{0,127}`.
Datos fuera de esas formas quedan excluidos, sin copiar filas o mensajes crudos.
Un nombre como `Vlan10` se conserva como interfaz, sin inventar una VLAN o LAN.

Cada observación conserva `source`, `driver`, `network`, `vrf`, `interfaces`,
`route_protocol` e `evidence_rows`. El campo adicional `evidence` contiene pares
`snapshot_index`/`row_index` para desambiguar tablas repetidas del mismo origen.
Solo se deduplican hechos exactos; interfaces o VRF distintas no se mezclan ni
se coalescen CIDR. `excluded` incluye procedencia y un motivo de conjunto finito,
sin credenciales ni valores arbitrarios de excepción.

Esta evidencia por sí sola no expande destinos: solo el plan opt-in descrito arriba
puede hacerlo tras validar allowlist y presupuesto. No autoriza recorrer rutas
recursivamente ni evitar ACL y no valida conectividad. VRF no-default o desconocida,
versiones OEM y permisos físicos continúan pendientes de validación separada.

La estructura queda separada y cubierta con pruebas simuladas. El soporte real de
comandos y plantillas depende de fabricante, versión y permisos. Sigue pendiente
validar la colección contra switches reales; no se certifica un mapa L1 completo.
El descubrimiento automático de switches/drivers, la normalización de identidades
recíprocas y la incorporación del resultado al inventario físico no están implementados.
