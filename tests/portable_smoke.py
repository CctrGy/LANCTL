"""Check the six portable console entry points without modifying user data."""

import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def main(directory, version):
    root = Path(directory).resolve(strict=True)
    environment = dict(os.environ)
    with TemporaryDirectory(prefix="lanctl-portable-smoke-") as temporary:
        environment["LANCTL_DATA_DIR"] = temporary
        environment["LANCTL_SECRET_DIR"] = str(Path(temporary) / "access")
        environment["LANCTL_DATA_SCOPE"] = "user"
        environment.pop("LANCTL_SERVICE_MODE", None)
        return check_launchers(root, version, environment)


def check_launchers(root, version, environment):
    for launcher in ("LANCTL", "lanip", "lanwire", "lanrack", "lanaccess", "lanmon"):
        for option in ("--version", "--help"):
            result = subprocess.run(
                [str(root / f"{launcher}.exe"), option],
                cwd=root,
                env=environment,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=30,
                check=False,
            )
            if result.returncode:
                raise RuntimeError((launcher, option, result.stdout, result.stderr))
            if option == "--version" and result.stdout.split()[-1:] != [version]:
                raise RuntimeError((launcher, "version mismatch", version, result.stdout))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1], sys.argv[2]))
