# Firma, permisos y confianza de plugins

La instalación de un LCP no lo activa. `plugin verify ARCHIVO.lcp` comprueba su
integridad y muestra su firma; `UNSIGNED` no identifica un editor autorizado.
Conceder permisos tampoco firma un paquete ni autoriza a su editor.

Para runtime `trusted`, la activación verifica integridad, compatibilidad,
dependencias, los permisos solicitados, firma Ed25519 válida, autorización
explícita de su editor y confirmación de código en proceso (`--trust`).
`plugin publisher trust ARCHIVO.lcp` acepta únicamente un LCP firmado válido:
revisa el origen y la huella antes de decidir autorizarlo. No se debe ejecutar
ese comando de forma automática para solucionar un bloqueo.

Un paquete sin firma necesita una nueva distribución firmada por su editor.
Una firma válida de editor no autorizado requiere una decisión de confianza
separada. Un editor revocado sigue bloqueado aunque se hayan concedido todos
los permisos o guardado anteriormente `--trust`. Reinstalar o marcar permisos
no debe eludir esos controles.

El detalle TUI muestra firma y confirmación de código en proceso, además de
permisos solicitados/concedidos. Esa confirmación no representa la confianza
actual del editor; la activación la consulta por separado. El TUI de información
no firma, concede permisos ni autoriza editores. La CLI conserva la gestión
explícita mediante `plugin info`, `permissions`, `verify` y `publisher`.

## Distribución incluida revisada el 13/12/2026

| LCP | Runtime | Firma incluida |
| --- | --- | --- |
| lanctl.analysis.mac-vendor | trusted | ausente |
| lanctl.discovery.mdns-ssdp | trusted | ausente |
| lanctl.discovery.windows-smb | trusted | ausente |
| lanctl.network.wol | trusted | ausente |
| lanctl.lab.network-emulator | isolated | ausente |

Los cuatro paquetes `trusted` permanecen bloqueados correctamente. `isolated`
no exige confianza de código en proceso, pero conserva integridad, permisos y
el contrato de su runtime; no se presenta como código firmado. El ejemplo
declarativo integrado generado por el core no es uno de estos cinco LCP.

P40/P42 siguen abiertos para la decisión de identidad/editor de firma y una
distribución firmada e instalación real verificadas. No se ha creado una
identidad oficial ni firmado/modificado ningún LCP. La matriz y hashes exactos
están en `.docs/lanctl/task-batches/T06-01.bundle-inventory.json` del proyecto
contenedor; estos datos describen esos bytes, no paquetes futuros.
