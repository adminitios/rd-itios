"""Validate Arch launchers against archive contents, never host symlinks."""

import io
import posixpath
import shlex
import subprocess
import sys
import tarfile


def verify(path):
    raw = subprocess.check_output(["zstd", "-dc", str(path)])
    with tarfile.open(fileobj=io.BytesIO(raw)) as archive:
        members = {m.name.removeprefix("./").rstrip("/"): m for m in archive}

        def resolve(name):
            name = name.lstrip("/")
            for _ in range(20):
                item = members[name]
                if not item.issym():
                    return item
                target = item.linkname
                name = posixpath.normpath(
                    target.lstrip("/")
                    if target.startswith("/")
                    else posixpath.join(posixpath.dirname(name), target)
                )
            raise ValueError("Symlink cycle")

        def read(name):
            return archive.extractfile(resolve(name)).read()

        def executable(name):
            item = resolve(name)
            assert item.isfile() and item.mode & 0o111, name
            assert read(name).startswith(b"\x7fELF"), name

        for command in ("rd.itios", "rustdesk"):
            executable("usr/bin/" + command)
        for name in ("rustdesk.desktop", "rustdesk-link.desktop"):
            desktop = read("usr/share/rustdesk/files/" + name).decode()
            for line in desktop.splitlines():
                if line.startswith(("Exec=", "TryExec=")):
                    executable("usr/bin/" + shlex.split(line.split("=", 1)[1])[0])
                if line.startswith("Icon="):
                    icon = line.split("=", 1)[1]
                    assert read(f"usr/share/icons/hicolor/256x256/apps/{icon}.png")
        service = read("usr/share/rustdesk/files/rustdesk.service").decode()
        assert "Alias=rd.itios.service" in service.split("[Install]", 1)[1]
        start = next(x for x in service.splitlines() if x.startswith("ExecStart="))
        executable(shlex.split(start.split("=", 1)[1])[0])
        metadata = read(".PKGINFO").decode()
        assert "pkgname = rustdesk\n" in metadata
        assert "pkgver = 1.5.3-2\n" in metadata
    print(
        "PASS: executable targets, desktop icons, service alias, package upgrade version"
    )


if __name__ == "__main__":
    verify(sys.argv[1])
