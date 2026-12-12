# Especificaciones

## Plataformas e interfaces

Windows x64 dispone de instalador y ZIP portable; Linux amd64 y arm64 dispone
de paquetes DEB y tarballs. Raspberry Pi OS requiere un sistema de 64 bits.
Los binarios publicados son autocontenidos y no necesitan Python instalado.
La GUI de LANIP de v0.3.3 necesita WebView2 Runtime en Windows. Linux mantiene
CLI/TUI; esta entrega no incluye un paquete gráfico Linux.

## Datos y servicios

Los proyectos VLF permiten intercambiar inventarios y trabajo compartido.
La suite utiliza SQLite y documentos JSON versionados, separa las credenciales
de los binarios y ofrece exportación de resultados. LANWIRE administra el
cableado y LANRACK la disposición física; LANMON registra eventos y estado.

El acceso remoto SSH/HTTPS se habilita mediante configuración local explícita.
Los plugins LCP aplican validaciones, límites y auditoría; el aislamiento de
procesos no constituye una frontera contra código deliberadamente hostil.

## Límites

El descubrimiento depende de permisos, interfaces, firewall y herramientas
disponibles. Un dispositivo puede estar conectado aunque no responda a ICMP
o ARP. La suite no debe ser la única copia de un inventario importante.

Los detalles técnicos se mantienen en la
[documentación del repositorio](https://github.com/CctrGy/LANCTL/tree/main/docs),
las [limitaciones](https://github.com/CctrGy/LANCTL/blob/main/docs/KNOWN-ISSUES.md)
y las [notas de v0.3.3](https://github.com/CctrGy/LANCTL/blob/v0.3.3/docs/RELEASE-0.3.3.md).
