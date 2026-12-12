# Instalación de la entrega estable

La entrega seleccionada es
[v0.3.3](https://github.com/CctrGy/LANCTL/releases/tag/v0.3.3), publicada el
14 de octubre de 2026. Los archivos seleccionados y sus URLs exactas se
mantienen en `publication.json`; no se deducen de la versión de trabajo.

1. Abre la release y selecciona Windows x64, Linux amd64 o Linux arm64.
2. Descarga el instalador o paquete y el archivo `SHA256SUMS.txt` de esa release.
3. Compara el SHA-256 antes de ejecutar o instalar el archivo.
4. Conserva una copia de proyectos, configuración y credenciales al actualizar.

Windows ofrece Setup y ZIP portable. La GUI necesita WebView2 Runtime.
Linux ofrece DEB y tarballs; el tarball no administra servicios systemd.
La arquitectura del archivo debe coincidir con la del sistema.

Las [instrucciones completas de instalación](https://github.com/CctrGy/LANCTL/blob/v0.3.3/docs/INSTALL.md)
describen permisos, ubicaciones de datos, servicios y actualización.
El SHA-256 comprueba integridad; la firma digital de los ejecutables depende
de los certificados configurados en la publicación.
