# -*- coding: utf-8 -*-
"""A3: generic verification adapter contract.

Web projects can wrap Playwright/e2e, libraries can wrap tests/build/import,
services can wrap health checks. The core never hardcodes Playwright or any
external repository. Evidence is plain JSON with checks/runtime_errors.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

SCHEMA = "vibe-delivery-verification@1.0.0"


def _resolve(root: Path, value: Any) -> Path:
    path = Path(str(value)).expanduser()
    return path.resolve() if path.is_absolute() else (root / path).resolve()


def _json_get(data: Any, key: str) -> Any:
    value = data
    for part in str(key).split("."):
        if isinstance(value, dict):
            value = value.get(part)
        else:
            return None
    return value


def _check_item(item: dict[str, Any], *, root: Path, returncode: int, stdout: str, stderr: str) -> tuple[str, bool, str]:
    kind = str(item.get("type") or "")
    label = str(item.get("id") or kind or "check")
    if kind == "exit_code":
        ok = returncode == int(item.get("expected", 0))
        return label, ok, f"returncode={returncode}"
    if kind == "stdout_contains":
        needle = str(item.get("text") or "")
        ok = needle in stdout
        return label, ok, f"contains={needle!r}"
    if kind == "stderr_contains":
        needle = str(item.get("text") or "")
        ok = needle in stderr
        return label, ok, f"contains={needle!r}"
    if kind == "file_exists":
        path = _resolve(root, item.get("path") or "")
        ok = path.is_file()
        return label, ok, f"path={item.get('path')}"
    if kind in ("json_equals", "json_truthy", "json_all_true"):
        path = _resolve(root, item.get("path") or "")
        try:
            data = json.loads(path.read_text(encoding="utf-8-sig")) if path.is_file() else None
        except (OSError, ValueError):
            data = None
        value = _json_get(data, str(item.get("key") or ""))
        if kind == "json_equals":
            ok = data is not None and value == item.get("expected")
        elif kind == "json_truthy":
            ok = bool(value)
        else:
            ok = isinstance(value, dict) and bool(value) and all(v is True for v in value.values())
        return label, ok, f"key={item.get('key')} value={value!r}"
    return label, False, f"unsupported_check_type={kind}"


def run_adapter(adapter: dict[str, Any], *, root: str | Path, out_dir: str | Path, env: dict[str, str] | None = None) -> dict[str, Any]:
    root_path = Path(root).expanduser().resolve()
    out = Path(out_dir).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    adapter = adapter if isinstance(adapter, dict) else {}
    adapter_id = str(adapter.get("id") or "verification")
    command = adapter.get("command")
    if not isinstance(command, list) or not command:
        raise ValueError("verification adapter command must be a non-empty list")
    tokens = [str(token) for token in command]
    if tokens[0] in ("python", "python3", "py"):
        tokens[0] = sys.executable
    timeout = int(adapter.get("timeout_seconds") or 120)
    started = time.monotonic()
    run_env = dict(os.environ); run_env.setdefault("PYTHONIOENCODING", "utf-8")
    if env:
        run_env.update({str(k): str(v) for k, v in env.items()})
    try:
        completed = subprocess.run(tokens, cwd=str(root_path), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, env=run_env)
        returncode = completed.returncode
        stdout = completed.stdout or ""
        stderr = completed.stderr or ""
        timed_out = False
    except subprocess.TimeoutExpired as exc:
        returncode = 124; stdout = str(exc.stdout or ""); stderr = str(exc.stderr or "") + f"\ntimeout after {timeout}s"; timed_out = True
    elapsed = int((time.monotonic() - started) * 1000)
    stdout_path = out / "verify.stdout.txt"; stderr_path = out / "verify.stderr.txt"
    stdout_path.write_text(stdout, encoding="utf-8"); stderr_path.write_text(stderr, encoding="utf-8")
    checks: dict[str, bool] = {"exit_code": returncode in set(adapter.get("expected_exit_codes") or [0])}
    details: list[dict[str, Any]] = []
    for item in adapter.get("checks") or []:
        if not isinstance(item, dict):
            continue
        label, ok, detail = _check_item(item, root=root_path, returncode=returncode, stdout=stdout, stderr=stderr)
        checks[label] = bool(ok)
        details.append({"id": label, "ok": bool(ok), "detail": detail})
    if not details:
        checks["exit_code"] = returncode == 0
    compare_status = str(adapter.get("compare_status") or "not_applicable")
    compare_path = adapter.get("compare_report")
    if compare_path:
        cpath = _resolve(root_path, compare_path)
        try:
            compare_status = str(json.loads(cpath.read_text(encoding="utf-8-sig")).get("status") or "missing")
        except (OSError, ValueError):
            compare_status = "missing"
        checks["before_after_compare"] = compare_status not in ("regressed", "missing", "blocked")
    runtime_errors = 0 if not timed_out and returncode in set(adapter.get("expected_exit_codes") or [0]) else 1
    passed = bool(checks) and all(checks.values()) and runtime_errors == 0
    report = {
        "schema_version": SCHEMA, "adapter_id": adapter_id, "kind": adapter.get("kind") or "command",
        "status": "pass" if passed else "fail", "checks": checks, "check_details": details,
        "runtime_errors": runtime_errors, "returncode": returncode, "timed_out": timed_out,
        "compare_status": compare_status, "elapsed_ms": elapsed, "command": tokens,
        "logs": {"stdout": str(stdout_path), "stderr": str(stderr_path)},
        "artifacts": [{"path": str(path), "sha256": _sha(path)} for path in sorted(out.glob("*")) if path.is_file() and path.name != "VERIFICATION.json"],
        "note": "Adapter-based verification: Playwright/e2e/tests/build/import/health checks are wrapped by the project, never hardcoded in core. Change policy consumes this report's status/checks/runtime_errors.",
    }
    (out / "VERIFICATION.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def _sha(path: Path) -> str:
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()
