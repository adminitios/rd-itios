"""Candidate for pinned RustDesk 1.5.3, apply AFTER generic branding patches.

Fail closed on source drift; never use RDGen allow_custom_update.py with this.
Requires independent compilation and end-to-end upgrade tests before release.
"""

import argparse
import base64
import re
from pathlib import Path


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError("Unexpected source anchor: " + old[:100])
    return text.replace(old, new, 1)


def prepare(root, public_key):
    key = base64.b64decode(public_key, validate=True)
    if len(key) != 32:
        raise ValueError("Expected 32-byte Ed25519 public key")
    names = [
        "libs/hbb_common/src/lib.rs",
        "src/common.rs",
        "src/updater/artifact.rs",
        "src/update_metadata.rs",
        "src/update_metadata/artifact.rs",
    ]
    original = {n: (root / n).read_text(encoding="utf-8") for n in names}
    edited = dict(original)
    n = names[0]
    edited[n] = once(
        original[n],
        '"https://api.rustdesk.com/version/latest"',
        '"https://rd.itios.ru/api/version/latest"',
    )
    n = names[1]
    s = original[n]
    s = once(
        s,
        "pub fn check_software_update() {\n    if is_custom_client() {\n        return;\n    }",
        "pub fn check_software_update() {\n    // rd.itios: signed updates from our own release channel.",
    )
    s = once(
        s,
        'if url.scheme() != "https" || url.host_str() != Some("github.com") {',
        'if url.scheme() != "https" || url.host_str() != Some("rd.itios.ru") {',
    )
    s = s.replace(
        '["rustdesk", "rustdesk", "releases", "tag",',
        '["updates", "rd-itios", "releases", "tag",',
    )
    s = s.replace(
        "https://github.com/rustdesk/rustdesk/releases/tag/",
        "https://rd.itios.ru/updates/rd-itios/releases/tag/",
    )
    s = s.replace(
        "https://api.rustdesk.com/version/latest",
        "https://rd.itios.ru/api/version/latest",
    )
    edited[n] = s
    n = names[2]
    s = once(
        original[n],
        "https://github.com/rustdesk/rustdesk/releases/download/{release_id}/",
        "https://rd.itios.ru/updates/rd-itios/releases/download/{release_id}/",
    )
    s = once(
        s,
        'if !url.starts_with("https://github.com/")',
        'if !url.starts_with("https://rd.itios.ru/")',
    )
    s = once(
        s,
        'parsed.host_str() != Some("github.com")',
        'parsed.host_str() != Some("rd.itios.ru")',
    )
    s = once(
        s,
        'if owner != "rustdesk"\n        || repo != "rustdesk"',
        'if owner != "updates"\n        || repo != "rd-itios"',
    )
    s = s.replace(
        "https://github.com/rustdesk/rustdesk/releases/download/",
        "https://rd.itios.ru/updates/rd-itios/releases/download/",
    )
    edited[n] = s
    n = names[3]
    s = original[n]
    replacement = (
        "const TRUSTED_UPDATE_KEYS: &[TrustedUpdateKey] = &[TrustedUpdateKey {\n"
        '    key_id: "custom-update",\n    algorithm: SIGNATURE_ALGORITHM,\n'
        "    public_key: [" + ", ".join(map(str, key)) + "],\n}];"
    )
    s, count = re.subn(
        r"const TRUSTED_UPDATE_KEYS: &\[TrustedUpdateKey\] = &\[.*?\];",
        replacement,
        s,
        flags=re.DOTALL,
    )
    if count != 1:
        raise ValueError("Trusted key declaration not found exactly once")
    s = once(
        s,
        'const UPDATE_APP: &str = "rustdesk";',
        'const UPDATE_APP: &str = "rd.itios";',
    )
    s = once(
        s,
        'pub(crate) const PUBLIC_UPDATE_PACKAGE_ID: &str = "rustdesk";',
        'pub(crate) const PUBLIC_UPDATE_PACKAGE_ID: &str = "rd.itios";',
    )
    edited[n] = s
    n = names[4]
    edited[n] = once(
        original[n],
        "|| _parsed_url.host_str().is_none()",
        '|| _parsed_url.host_str() != Some("rd.itios.ru")\n                || _parsed_url.port().is_some()',
    )
    for name, text in edited.items():
        if text == original[name]:
            raise ValueError("No change: " + name)
    return original, edited


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--public-key", required=True)
    args = parser.parse_args()
    _, after = prepare(args.source, args.public_key)
    # All anchors are checked before touching any file.
    for name, text in after.items():
        (args.source / name).write_text(text, encoding="utf-8")
    print("Applied rd.itios own-host/own-key update candidate to 5 source files")
