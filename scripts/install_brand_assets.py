"""Install pre-rendered platform icons and separate light/dark window logos."""

import base64
import json
import shutil
from pathlib import Path


def install(root: Path, assets: Path) -> None:
    """Use repository assets; no network, signing or third-party image conversion."""
    copies = {
        "platform-icon.png": ["res/icon.png", "res/mac-icon.png"],
        "platform-icon.ico": [
            "res/icon.ico",
            "flutter/windows/runner/resources/app_icon.ico",
            "flutter/assets/icon.ico",
        ],
        "tray-icon.ico": ["res/tray-icon.ico"],
        "platform-icon.icns": ["flutter/macos/Runner/AppIcon.icns"],
        "window-logo-light.png": [
            "flutter/assets/logo.png",
            "flutter/assets/logo_light.png",
        ],
        "window-logo-dark.png": ["flutter/assets/logo_dark.png"],
        "platform-icon.svg": ["res/scalable.svg", "flutter/assets/icon.svg"],
        "icon-48.png": ["flutter/assets/icon.png"],
        "icon-32.png": ["res/32x32.png"],
        "icon-64.png": ["res/64x64.png"],
        "icon-128.png": ["res/128x128.png"],
        "icon-256.png": ["res/128x128@2x.png", "flutter/assets/128x128@2x.png"],
        "icon-44.png": ["res/mac-tray-dark-x2.png", "res/mac-tray-light-x2.png"],
    }
    for source, targets in copies.items():
        for target in targets:
            path = root / target
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(assets / source, path)
    icons = root / "flutter/macos/Runner/Assets.xcassets/AppIcon.appiconset"
    icons.mkdir(parents=True, exist_ok=True)
    entries = []
    for size in (16, 32, 128, 256, 512):
        for scale in (1, 2):
            pixels = size * scale
            filename = f"app_icon_{pixels}.png"
            shutil.copyfile(assets / f"icon-{pixels}.png", icons / filename)
            entries.append(
                {
                    "size": f"{size}x{size}",
                    "idiom": "mac",
                    "filename": filename,
                    "scale": f"{scale}x",
                }
            )
    (icons / "Contents.json").write_text(
        json.dumps({"images": entries, "info": {"version": 1, "author": "rd.itios"}}),
        encoding="utf-8",
    )
    # Launcher tooling may overwrite these resources; this installer also runs immediately before build.
    android = root / "flutter/android/app/src/main/res"
    for density, size in {
        "mdpi": 48,
        "hdpi": 72,
        "xhdpi": 96,
        "xxhdpi": 144,
        "xxxhdpi": 192,
    }.items():
        folder = android / f"mipmap-{density}"
        folder.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(assets / f"icon-{size}.png", folder / "ic_launcher.png")
    adaptive = android / "mipmap-anydpi-v26"
    adaptive.mkdir(parents=True, exist_ok=True)
    drawable = android / "drawable"
    drawable.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(
        assets / "android-foreground.png", drawable / "rd_itios_foreground.png"
    )
    (adaptive / "ic_launcher.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">'
        '<background android:drawable="@android:color/white"/>'
        '<foreground android:drawable="@drawable/rd_itios_foreground"/>'
        "</adaptive-icon>\n",
        encoding="utf-8",
    )
    ui = root / "src/ui.rs"
    text = ui.read_text(encoding="utf-8")
    import re

    start = text.index("pub fn get_icon() -> String {")
    end = text.index("\n}\n", start) + 3
    block = text[start:end]
    icon = base64.b64encode((assets / "icon-128.png").read_bytes()).decode()
    block, count = re.subn(
        r"data:image/png;base64,[A-Za-z0-9+/=]+",
        "data:image/png;base64," + icon,
        block,
    )
    if count != 2:
        raise ValueError("Expected macOS and non-macOS Sciter icon resources")
    text = text[:start] + block + text[end:]
    ui.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    install(Path.cwd(), Path(__file__).resolve().parent.parent / "assets")
    print("Installed rd.itios platform/tray icons and theme-aware window logos")
