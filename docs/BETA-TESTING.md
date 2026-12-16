# Guía para beta testers

Esta guía corresponde al canal beta de LANCTL. El candidato local se identifica
como `0.3.5-beta.8`; su numeración no acredita publicación ni estabilidad. La
[release estable `v0.3.5`](https://github.com/CctrGy/LANCTL/releases/tag/v0.3.5)
es una entrega anterior con sus propios paquetes y verificaciones. Por el orden
de versiones, una `0.3.5-beta.N` no actualiza automáticamente una `0.3.5` estable.

Prueba el candidato únicamente en redes propias o donde tengas autorización y
conserva una copia independiente de los proyectos `.vlf`. Mantén otro respaldo
del inventario durante las pruebas.

## Artefactos

| Plataforma | Instalador | Portable |
|---|---|---|
| Windows x64 | `LANCTL-VERSION-windows-x64-setup.exe` | `LANCTL-VERSION-windows-x64-portable.zip` |
| Linux amd64 | `lanctl_VERSION_amd64.deb` | `LANCTL-VERSION-linux-amd64.tar.gz` |
| Linux arm64 | `lanctl_VERSION_arm64.deb` | `LANCTL-VERSION-linux-arm64.tar.gz` |

Verifica primero el archivo descargado contra `SHA256SUMS.txt`. No mezcles
artefactos de versiones o arquitecturas diferentes.

## Recorrido mínimo de prueba

1. Instala o descomprime en un equipo de prueba y ejecuta `lanctl --version`.
2. Comprueba `lanctl /?` y la versión de los seis launchers.
3. Crea un proyecto vacío y confirma que no hereda dispositivos.
4. Escanea una red pequeña autorizada y edita dos elementos.
5. Guarda, cierra completamente y vuelve a abrir el proyecto.
6. Crea un segundo proyecto y confirma que los inventarios no se mezclan.
7. Cambia de proyecto con modificaciones pendientes y comprueba el aviso.
8. Prueba hardware relevante: Raspberry Pi, ESP, impresora, cámara o NAS.
9. En Linux prueba la CLI/TUI como usuario normal; prueba systemd solamente con
   el DEB y un proyecto de servicio preparado expresamente.
10. Desinstala y confirma que proyectos, configuración y datos permanecen.

Al informar de un problema incluye plataforma, arquitectura, versión exacta,
comando, resultado esperado y observado. Adjunta los registros después de
revisar que no contienen direcciones, nombres o credenciales que no quieras
compartir.

## Puerta de publicación

Un artefacto solo se considera verificado si se ha instalado o ejecutado en su
plataforma y arquitectura reales. Una revisión estática o una compilación
cruzada no sustituye esa prueba. Los resultados de Windows, Linux amd64 y Linux
arm64 deben registrarse por separado.


## Cómo registrar el alcance de una validación

| Evidencia | Datos que debe incluir |
| --- | --- |
| Código fuente | Commit y diff local si existe, versión de Python, dependencias, comando y resultado; omisiones y subtests por separado. |
| Recorrido CLI/TUI | Launcher, comando o acción, terminal y sistema, resultado esperado y observado. Una prueba automatizada no demuestra interacción en todas las terminales. |
| Binario y paquete | Versión exacta, arquitectura, nombre del archivo, SHA-256 y origen de construcción. |
| Instalación | Setup, portable, DEB o tarball; instalación, actualización, desinstalación y conservación de datos comprobadas por separado. |
| Acceso o red real | Interfaz, alcance autorizado y entorno representativo; omite secretos en el informe. Un laboratorio simulado no certifica el hardware real. |

Windows x64, Linux amd64/arm64 y Raspberry Pi OS de 64 bits son las plataformas
objetivo documentadas. La tabla de artefactos describe sus formatos, no acredita
que los paquetes del candidato hayan sido construidos o probados. Los resultados
de una release anterior o de otro commit no se trasladan al candidato.

Los plugins oficiales pueden disponer solo de fuentes ZIP. Un origen oficial o
un hash no sustituye la firma ni la confianza requeridas por `trusted`. Revocar
su acceso al Core no prueba la terminación de los hilos heredados que ya se
ejecutan dentro del proceso. Conserva los avisos de reinicio y las
[limitaciones conocidas](KNOWN-ISSUES.md).

El descubrimiento profundo puede producir cobertura parcial; no presupone una
reconstrucción completa del cableado físico. Los contextos VRF distintos de
`default` quedan fuera del alcance revisado. La verificación con switches y
terminales reales requiere evidencia propia; consulta [Deep scan](DEEP-SCAN.md).
