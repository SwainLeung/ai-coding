# -*- coding: utf-8 -*-
"""Admission/quality-gate check for local CLI plugins (no runtime host required)."""

from __future__ import annotations

import argparse
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _resolve(plugin_dir: Path, workspace: Path, value: str) -> Path | None:
    raw = str(value or "").strip()
    if not raw:
        return None
    candidates = [plugin_dir / raw, workspace / raw, Path(raw)]
    for candidate in candidates:
        try:
            if candidate.exists():
                return candidate.resolve()
        except OSError:
            pass
    for token in shlex.split(raw):
        if token.startswith("-"):
            continue
        token = token.strip("\"'")
        for base in (plugin_dir, workspace):
            candidate = base / token
            if candidate.exists():
                return candidate.resolve()
    return None


def _run_gate(plugin_dir: Path, gate: str) -> dict:
    tokens = shlex.split(gate)
    if not tokens:
        return {"ok": False, "error": "empty command"}
    if tokens[0] in ("python", "python3", "py"):
        tokens[0] = sys.executable
    elif tokens[0].endswith(".py"):
        tokens = [sys.executable, str(plugin_dir / tokens[0])] + tokens[1:]
    try:
        result = subprocess.run(tokens, cwd=str(plugin_dir), capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"ok": False, "error": str(exc)}
    return {"ok": result.returncode == 0, "returncode": result.returncode, "stdout_tail": result.stdout[-1200:], "stderr_tail": result.stderr[-1200:]}


def check_plugin(plugin_dir: Path, workspace: Path | None = None, *, run: bool = False) -> dict:
    plugin_dir = plugin_dir.resolve()
    workspace = (workspace or plugin_dir.parents[1] if plugin_dir.parent.name == "plugins" else workspace or plugin_dir).resolve()
    errors: list[str] = []
    warnings: list[str] = []
    manifest_path = plugin_dir / "plugin.json"
    if not manifest_path.is_file():
        return {"ok": False, "plugin": str(plugin_dir), "errors": ["plugin.json not found"], "warnings": []}
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    except ValueError as exc:
        return {"ok": False, "plugin": str(plugin_dir), "errors": [f"invalid plugin.json: {exc}"], "warnings": []}

    for key in ("id", "name", "version", "api_version", "runtime", "entry", "description", "tools", "quality_gates", "output_contract"):
        if not manifest.get(key) and manifest.get(key) != 0:
            errors.append(f"manifest missing {key}")
    if manifest.get("kind") not in (None, "local-cli"):
        errors.append("kind must be local-cli (or omitted for legacy local plugins)")
    if manifest.get("version") and not re.match(r"^[0-9]+\.[0-9]+\.[0-9]+$", str(manifest.get("version"))):
        errors.append("version must be semver")
    entry = plugin_dir / str(manifest.get("entry") or "")
    if not entry.is_file():
        errors.append(f"entry not found: {manifest.get('entry')}")

    tools = manifest.get("tools") if isinstance(manifest.get("tools"), list) else []
    if not tools:
        errors.append("tools must be a non-empty list")
    for index, tool in enumerate(tools):
        if not isinstance(tool, dict):
            errors.append(f"tools[{index}] must be an object with name/command")
            continue
        for key in ("name", "description", "command", "parameters"):
            if not tool.get(key):
                errors.append(f"tools[{index}] missing {key}")
        if tool.get("command") and str(manifest.get("entry") or "") not in str(tool.get("command")):
            warnings.append(f"tools[{index}] command does not mention entry {manifest.get('entry')}")

    execution = manifest.get("execution")
    if execution is None:
        warnings.append("execution contract missing (legacy local plugin)")
    elif not isinstance(execution, dict):
        errors.append("execution must be an object")
    else:
        if execution.get("mode") not in ("sync", "async"):
            errors.append("execution.mode must be sync or async")
        try:
            if int(execution.get("timeout_seconds", 0)) <= 0:
                errors.append("execution.timeout_seconds must be positive")
        except (TypeError, ValueError):
            errors.append("execution.timeout_seconds must be an integer")
        for key in ("cacheable", "parallel_safe", "requires_approval", "evidence_contract"):
            if key in execution and not isinstance(execution.get(key), bool):
                errors.append(f"execution.{key} must be boolean")
        for key in ("mutates_workspace", "mutates_site"):
            if key in execution and not isinstance(execution.get(key), bool):
                errors.append(f"execution.{key} must be boolean")
        if "mutates_workspace" not in execution and "mutates_site" not in execution:
            warnings.append("execution.mutates_workspace is not declared; assuming false")

    contract = manifest.get("output_contract") if isinstance(manifest.get("output_contract"), dict) else {}
    if contract.get("deterministic") is not True:
        errors.append("output_contract.deterministic must be true")
    if contract.get("site_plugin_required") is True:
        errors.append("output_contract.site_plugin_required must be false for a local plugin")

    gates = manifest.get("quality_gates") if isinstance(manifest.get("quality_gates"), dict) else {}
    gate_report = {}
    for name in ("sdd", "ddd", "bdd", "tdd"):
        value = gates.get(name)
        if not value:
            errors.append(f"quality_gates missing {name}")
            continue
        path = _resolve(plugin_dir, workspace, str(value))
        gate_report[name] = {"value": value, "resolved": str(path) if path else None}
        if path is None:
            errors.append(f"quality_gates.{name} path/command target not found: {value}")
            continue
        if name == "sdd":
            if path.is_file() and not re.search(r"FR-\d{3}", path.read_text(encoding="utf-8", errors="replace")):
                errors.append("quality_gates.sdd file has no FR-### requirement")
            elif path.is_dir() and not (path / "spec.md").is_file():
                errors.append("quality_gates.sdd directory has no spec.md")
        if name == "bdd":
            features = path if path.is_dir() else path.parent / "features"
            if not list(features.glob("*.feature")):
                warnings.append("quality_gates.bdd has no *.feature files next to runner")

    runs = {}
    if run:
        for name in ("bdd", "tdd"):
            value = gates.get(name)
            if value and _resolve(plugin_dir, workspace, str(value)) is not None:
                runs[name] = _run_gate(plugin_dir, str(value))
                gate_report[name]["run"] = runs[name]
                if not runs[name].get("ok"):
                    errors.append(f"quality_gates.{name} command failed")
    return {"ok": not errors, "plugin": str(plugin_dir), "id": manifest.get("id"), "kind": manifest.get("kind") or "local-cli", "tools": [t.get("name") for t in tools if isinstance(t, dict)], "quality_gates": gate_report, "runs": runs, "errors": errors, "warnings": warnings}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate a local CLI plugin and its quality gates")
    parser.add_argument("--plugin", required=True, help="Path to the plugin directory")
    parser.add_argument("--workspace", default=None)
    parser.add_argument("--run", action="store_true", help="Run BDD and TDD quality gates")
    parser.add_argument("--report", default=None)
    args = parser.parse_args(argv)
    report = check_plugin(Path(args.plugin), Path(args.workspace) if args.workspace else None, run=args.run)
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.report:
        out = Path(args.report); out.parent.mkdir(parents=True, exist_ok=True); out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
