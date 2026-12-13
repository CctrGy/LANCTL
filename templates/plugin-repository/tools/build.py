"""Build the dedicated plugin payload using the installed LANCTL SDK."""

import argparse
import json
from pathlib import Path

from lanctl.core.plugins.package import build_package

if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--signing-key")
    args = parser.parse_args()
    manifest = json.loads((root / "plugin/plugin.info").read_text(encoding="utf-8"))
    output = root / "dist" / f"{manifest['id']}-{manifest['version']}.lcp"
    print(
        build_package(root / "plugin", output, overwrite=True, signing_key=args.signing_key)["path"]
    )
