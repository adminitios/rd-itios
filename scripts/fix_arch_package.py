"""Correct the branded Arch launch paths while retaining upgrade compatibility."""

from pathlib import Path


def patch(root):
    path = root / "res/PKGBUILD"
    text = path.read_text()
    replacements = {
        "pkgrel=0": "pkgrel=2",
        "ln -s /usr/share/rustdesk/rustdesk usr/bin/rustdesk": (
            "ln -s /usr/share/rustdesk/rd.itios usr/bin/rd.itios"
            " && ln -s rd.itios usr/bin/rustdesk"
        ),
    }
    for old, new in replacements.items():
        if text.count(old) != 1:
            raise ValueError(f"Expected exactly one Arch anchor: {old}")
        text = text.replace(old, new)
    anchor = '  install -Dm 644 $HBB/res/scalable.svg "${pkgdir}/usr/share/icons/hicolor/scalable/apps/rustdesk.svg"'
    if text.count(anchor) != 1:
        raise ValueError("Missing icon packaging anchor")
    text = text.replace(
        anchor,
        anchor
        + '\n  ln -s rustdesk.png "${pkgdir}/usr/share/icons/hicolor/256x256/apps/rd.itios.png"'
        + '\n  ln -s rustdesk.svg "${pkgdir}/usr/share/icons/hicolor/scalable/apps/rd.itios.svg"'
        + '\n  printf "\\nAlias=rd.itios.service\\n" >> "${pkgdir}/usr/share/rustdesk/files/rustdesk.service"',
    )
    path.write_text(text)


if __name__ == "__main__":
    patch(Path.cwd())
