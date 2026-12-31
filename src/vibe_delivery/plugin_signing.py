# -*- coding: utf-8 -*-
"""插件签名与来源校验（Ed25519）。

签名覆盖：manifest（去掉 signature 字段）+ 插件目录内全部文件摘要。
私钥不入库；公钥写入 config/plugin-trust.json 的 public_keys。
"""

from __future__ import annotations

import base64
import hashlib
import json
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey


def _digest(path: Path) -> str:
    data = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def payload(plugin_dir: Path, manifest: dict) -> bytes:
    files = []
    for path in sorted(plugin_dir.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(plugin_dir).as_posix()
        if rel == "plugin.sig" or "__pycache__" in rel or rel.endswith(".pyc"):
            continue
        files.append({"path": rel, "sha256": _digest(path)})
    body = {"manifest": {k: v for k, v in manifest.items() if k != "signature"}, "files": files}
    return json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sign(plugin_dir: Path, private_key: Ed25519PrivateKey) -> str:
    manifest = json.loads((plugin_dir / "plugin.json").read_text(encoding="utf-8"))
    signature = base64.b64encode(private_key.sign(payload(plugin_dir, manifest))).decode("ascii")
    (plugin_dir / "plugin.sig").write_text(signature + "\n", encoding="ascii")
    return signature


def verify(plugin_dir: Path, manifest: dict, public_key: Ed25519PublicKey) -> tuple[bool, str]:
    sig_path = plugin_dir / "plugin.sig"
    if not sig_path.is_file():
        return False, "plugin.sig missing"
    try:
        signature = base64.b64decode(sig_path.read_text(encoding="ascii").strip())
        public_key.verify(signature, payload(plugin_dir, manifest))
        return True, "ok"
    except Exception as exc:  # invalid signature / malformed
        return False, f"signature invalid: {exc}"


def private_from_hex(value: str) -> Ed25519PrivateKey:
    return Ed25519PrivateKey.from_private_bytes(bytes.fromhex(value.strip()))


def public_from_hex(value: str) -> Ed25519PublicKey:
    return Ed25519PublicKey.from_public_bytes(bytes.fromhex(value.strip()))


def public_hex(private_key: Ed25519PrivateKey) -> str:
    raw = private_key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return raw.hex()
