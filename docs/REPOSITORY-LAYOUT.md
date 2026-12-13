# Organización del repositorio

| Ruta | Función |
| --- | --- |
| `src/` | Aplicaciones, Core e interfaces CLI/TUI |
| `tests/` | Pruebas y contratos |
| `bundled/`, `assets/` | Recursos distribuidos |
| `bundled/*.lcp` | Paquetes de plugins incluidos; las fuentes están en repositorios independientes |
| `packaging/`, `scripts/`, `.github/` | Instaladores, compilación y publicación |
| `tools/`, `repositoryTerminal/` | Generación, validación y mantenimiento |
| `reference/` | Referencia web de comandos |
| `docs/` | Guías vigentes, contratos y seguimiento del trabajo pendiente |

Los datos locales están en `data/`, el entorno Python en `.venv/` y los informes
regenerables en `.tool-reports/`. Estas rutas se excluyen de Git. Los informes
de idiomas se reproducen según [LANG.md](LANG.md#informes-locales-de-auditoria).
Las guías se mantienen en el repositorio para que un checkout independiente
pueda entenderse, validarse y compilarse.

`run.cmd` ejecuta el checkout. `install.cmd` accede a las herramientas Windows
de compilación e instalación. `repositoryTerminal/terminal-profile.cmd` gestiona
el perfil de terminal. `install.ps1` e `install.sh` son los instaladores remotos
publicados; sus rutas se conservan. La ayuda completa se obtiene con
`python tools/fullHelp.py`.

Git recupera contenido guardado en commits conservados. No protege datos
ignorados, archivos nuevos sin commit ni cambios locales que nunca se hayan
guardado en un commit. Las notas históricas retiradas pueden consultarse en
el historial; las releases generan sus notas mediante GitHub.
