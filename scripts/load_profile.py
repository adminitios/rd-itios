import base64
import json
import os
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
profile = json.loads((root / "profile.json").read_text(encoding="utf-8"))
platform = sys.argv[1]
defaults = {
    "theme": "light",
    "access-mode": "custom",
    "verification-method": "use-both-passwords",
    "approve-mode": "password-click",
    "allow-hide-cm": "N",
    "direct-server": "N",
    "allow-remove-wallpaper": "Y",
    "enable-check-update": "Y",
}
for field, option in {
    "enableKeyboard": "enable-keyboard",
    "enableClipboard": "enable-clipboard",
    "enableFileTransfer": "enable-file-transfer",
    "enableAudio": "enable-audio",
    "enableTCP": "enable-tunnel",
    "enableRemoteRestart": "enable-remote-restart",
    "enableRecording": "enable-record-session",
    "enableBlockingInput": "enable-block-input",
    "enableRemoteModi": "allow-remote-config-modification",
    "enablePrinter": "enable-remote-printer",
    "enableCamera": "enable-camera",
    "enableTerminal": "enable-terminal",
}.items():
    defaults[option] = "Y" if profile.get(field) else "N"
for line in profile["defaultManual"].splitlines():
    k, v = line.split("=", 1)
    defaults[k] = v
if platform == "windows-x86":
    defaults.pop("theme", None)
    defaults["allow-darktheme"] = "N"
custom = {
    "conn-type": "both",
    "app-name": "rd.itios",
    "enable-lan-discovery": "Y",
    "allow-auto-disconnect": "N",
    "default-settings": defaults,
    "override-settings": {},
}
values = {
    "server": profile["serverIP"],
    "serverPort": profile["serverPort"],
    "key": profile["key"],
    "apiServer": profile["apiServer"],
    "custom": base64.b64encode(json.dumps(custom).encode()).decode(),
    "appname": "rd.itios",
    "compname": "Purslane Ltd",
    "urlLink": "https://rd.itios.ru",
    "downloadLink": "https://rd.itios.ru",
    "delayFix": "true",
    "xOffline": "false",
    "removeNewVersionNotif": "false",
    "rdgen": "false",
    "hidecm": "false",
    "iconlink_url": "local",
    "logolink_url": "local",
    "privacylink_url": "false",
    "androidappid": "com.carriez.flutter_hbb",
    "filename": "rd-itios-1.5.3-r1",
    "update_public_key": profile["update_public_key"],
}
with open(os.environ["GITHUB_ENV"], "a", encoding="utf-8") as f:
    for k, v in values.items():
        if "\n" in v or "\r" in v:
            raise ValueError("Multiline env value")
        f.write(k + "=" + v + "\n")
print("Loaded public rd.itios profile; no permanent password")
