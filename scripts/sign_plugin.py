# -*- coding: utf-8 -*-
"""插件签名工具：生成 Ed25519 密钥、签名插件目录。"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey  # noqa: E402
from cryptography.hazmat.primitives import serialization  # noqa: E402

from vibe_delivery.plugin_signing import private_from_hex, public_hex, sign  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sign a plugin directory (Ed25519) or generate a key.")
    parser.add_argument("--dir", dest="plugin_dir", help="Plugin directory containing plugin.json")
    parser.add_argument("--key-file", required=True, help="Hex-encoded Ed25519 private key file")
    parser.add_argument("--keygen", action="store_true", help="Generate a new key pair; writes private key to --key-file")
    args = parser.parse_args(argv)

    key_path = Path(args.key_file)
    if args.keygen:
        private = Ed25519PrivateKey.generate()
        raw = private.private_bytes(
            serialization.Encoding.Raw, serialization.PrivateFormat.Raw, serialization.NoEncryption()
        ).hex()
        key_path.parent.mkdir(parents=True, exist_ok=True)
        key_path.write_text(raw + "\n", encoding="ascii")
        print(json.dumps({"private_key_file": str(key_path), "public_key_hex": public_hex(private)}, ensure_ascii=False))
        return 0
    if not args.plugin_dir:
        print("--dir is required unless --keygen", file=sys.stderr)
        return 2
    private = private_from_hex(key_path.read_text(encoding="ascii"))
    signature = sign(Path(args.plugin_dir), private)
    print(json.dumps({"plugin": args.plugin_dir, "signature_file": "plugin.sig", "signature": signature[:24] + "..."}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
