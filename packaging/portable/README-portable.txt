LANCTL portable - CLI/TUI - 0.3.5
=================================================

Run LANCTL.exe, lanip.exe, lanwire.exe, lanrack.exe, lanaccess.exe or lanmon.exe
from this directory. LANMON provides direct monitoring commands. All tools store
mutable data in data/lanctl beside the executables. Each active project owns its
physical inventory in its workspace's physical/idf.db, included in the VLF.
The historical physical database remains
separate until explicitly imported with project import-physical. LANIP keeps its
logical and monitoring databases separate. The portable package does not modify PATH, ProgramData, the
registry, services, firewall rules, or SSH/HTTPS settings merely by opening a launcher. Preserve data/lanctl
when updating. Close all LANCTL tools, then replace all six executables together
with the matching version from the new archive. Remove only the retired
LANCTL-GUI.exe, lanctl-window.exe and landemo.exe helpers if they remain from an
older package. Keep your projects and data/lanctl.

Without arguments LANCTL uses the saved startup preference (CLI by default).
Keep independent backups of projects and data/lanctl before updating.

Optional Clink completion: run .\prepare.ps1 from a normal-user PowerShell,
or LANCTL.exe completions install. This registers only this directory's clink
folder for the current user, if Clink is detected. Re-running is safe.
Before moving/removing the portable directory, run .\prepare.ps1 -RemoveClink
or LANCTL.exe completions uninstall. Other script folders are not removed.
If Clink is installed only through a custom per-user path, use a normal CMD
with Clink and clink installscripts / clink uninstallscripts for that folder.
