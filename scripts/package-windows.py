# SPDX-License-Identifier: MIT

import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from windows_dependencies import DEPENDENCIES, DOWNLOAD_MARKER


ROOT_FILES = (
    "LICENSE", "README.md", "THIRD_PARTY_NOTICES.md", "Start-CVAT.ps1",
    "run-cvat.py", "windows_dependencies.py", "docs/packaging.md",
)
TREES = ("runtime", "server", "web")
REQUIRED = (
    "runtime/python/python.exe", "runtime/postgres/bin/initdb.exe",
    "runtime/redis/redis-server.exe", "runtime/opa.exe", "server/manage.py", "web/index.html",
)


def main() -> None:
    for path in (*ROOT_FILES, *REQUIRED):
        if not (ROOT / path).is_file():
            raise SystemExit(f"Missing release input: {path}")

    exclusions = [ROOT / "runtime" / target for dependency in DEPENDENCIES for _, target in dependency.paths]
    output = ROOT / "dist" / "CVAT-Windows-x64.zip"
    output.parent.mkdir(exist_ok=True)
    partial = output.with_suffix(".zip.tmp")
    with ZipFile(partial, "w", ZIP_DEFLATED, compresslevel=5) as archive:
        for name in ROOT_FILES:
            archive.write(ROOT / name, f"CVAT-Windows/{name}")
        for name in TREES:
            for path in sorted((ROOT / name).rglob("*")):
                if not path.is_file() or path.suffix in {".pyc", ".pyo"}:
                    continue
                if any(path.is_relative_to(exclusion) for exclusion in exclusions):
                    continue
                if path.parent == ROOT / "runtime" and path.name.startswith("."):
                    continue
                archive.write(path, "CVAT-Windows/" + path.relative_to(ROOT).as_posix())
        archive.writestr(f"CVAT-Windows/runtime/{DOWNLOAD_MARKER}", "")
    partial.replace(output)
    print(f"Built {output}")


if __name__ == "__main__":
    main()
