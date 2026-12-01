"""Bundle corresponding source and build inputs, excluding Git and runtime secrets."""

import subprocess
import tarfile
from pathlib import Path

root = Path.cwd()
paths = set(
    subprocess.check_output(["git", "ls-files", "--recurse-submodules", "-z"])
    .decode()
    .split("\0")
)
for folder in [".itios-build"]:
    for p in (root / folder).rglob("*"):
        if ".git" not in p.parts and p.is_file():
            paths.add(p.relative_to(root).as_posix())
for p in root.rglob("custom_.txt"):
    if ".git" not in p.parts:
        paths.add(p.relative_to(root).as_posix())
name = "rd-itios-1.5.3-r1-source.tar.gz"
with tarfile.open(name, "w:gz", compresslevel=4) as out:
    for name in sorted(paths):
        p = root / name
        if not name or not p.is_file() or ".git" in p.parts:
            continue
        if p.suffix.lower() in {".p12", ".pfx", ".jks", ".keystore"}:
            raise RuntimeError("Unexpected signing material in source selection")
        out.add(p, arcname="rd-itios-1.5.3/" + name, recursive=False)
print("Source bundle created without private signing material")
