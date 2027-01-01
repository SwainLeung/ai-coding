# -*- coding: utf-8 -*-
"""插件准入 lint：红线 / manifest / 工具上限 / 来源与签名 / 运行时一致性。"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.plugin_host import PluginError, PluginHost  # noqa: E402


def _policy(root: Path) -> dict:
    path = root / "plugins" / "plugin-policy.json"
    if not path.is_file():
        raise FileNotFoundError(f"plugin policy not found: {path}")
    return json.loads(path.read_text(encoding="utf-8-sig"))


def lint(root: Path) -> dict:
    root = root.resolve()
    policy = _policy(root)
    host = PluginHost(root)
    errors: list[str] = []
    warnings: list[str] = []
    results: list[dict] = []
    try:
        manifests = host.discover()
    except PluginError as exc:
        return {"ok": False, "root": str(root), "plugins": [], "errors": [str(exc)], "warnings": []}

    runtime_ok = True
    try:
        host.load()
    except PluginError as exc:
        runtime_ok = False
        errors.append(f"runtime load failed: {exc}")

    manifest_rules = policy.get("manifest", {})
    red = policy.get("red_lines", {})
    security = policy.get("security", {})
    id_pattern = re.compile(manifest_rules.get("id_pattern", r"^[a-z][a-z0-9-]*$"))
    semver = re.compile(manifest_rules.get("semver_pattern", r"^[0-9]+\.[0-9]+\.[0-9]+$"))
    max_tools = int(manifest_rules.get("max_tools_per_plugin", 3))
    allowed_sources = set(security.get("allowed_sources", ["plugins"]))
    default_source = security.get("default_source", "plugins")

    for plugin_id, manifest in sorted(manifests.items()):
        plugin_errors: list[str] = []
        for key in manifest_rules.get("required_fields", []):
            if not manifest.get(key) and manifest.get(key) != 0:
                plugin_errors.append(f"{plugin_id}: manifest missing {key}")
        if not id_pattern.match(plugin_id):
            plugin_errors.append(f"{plugin_id}: id does not match {id_pattern.pattern}")
        if not semver.match(str(manifest.get("version", ""))):
            plugin_errors.append(f"{plugin_id}: version is not semver: {manifest.get('version')!r}")
        tools = manifest.get("tools", [])
        if len(tools) > max_tools:
            plugin_errors.append(f"{plugin_id}: {len(tools)} tools > max {max_tools}")
        if plugin_id in set(red.get("core_ids", [])):
            plugin_errors.append(f"{plugin_id}: id is a red-line core capability")
        bad_provides = set(manifest.get("provides", [])) & set(red.get("forbidden_provides", []))
        if bad_provides:
            plugin_errors.append(f"{plugin_id}: provides red-line capability {sorted(bad_provides)}")
        for tool in tools:
            if any(str(tool).startswith(prefix) for prefix in red.get("forbidden_tool_prefixes", [])):
                plugin_errors.append(f"{plugin_id}: tool name hits red line: {tool}")
        source = manifest.get("source", default_source)
        if source not in allowed_sources:
            sig = host.plugins_dir / plugin_id / "plugin.sig"
            if security.get("external_source_requires_signature", True) and not sig.is_file():
                plugin_errors.append(f"{plugin_id}: external source {source!r} requires plugin.sig")
            elif source not in allowed_sources:
                plugin_errors.append(f"{plugin_id}: source {source!r} not in allowed_sources")

        if runtime_ok and plugin_id in host.records:
            actual = {name for name, tool in host.tools.items() if tool.plugin == plugin_id}
            declared = set(tools)
            if actual != declared:
                plugin_errors.append(f"{plugin_id}: declared tools {sorted(declared)} != registered {sorted(actual)}")
        elif runtime_ok:
            warnings.append(f"{plugin_id}: not enabled at runtime; tool registration not checked")

        errors.extend(plugin_errors)
        results.append(
            {
                "id": plugin_id,
                "version": manifest.get("version"),
                "tools": tools,
                "source": source,
                "status": "pass" if not plugin_errors else "fail",
                "errors": plugin_errors,
            }
        )

    return {
        "ok": not errors,
        "root": str(root),
        "plugins": results,
        "errors": errors,
        "warnings": warnings,
        "policy": "plugins/plugin-policy.json",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Plugin admission lint.")
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--report", default=None, help="Write JSON report to this path")
    args = parser.parse_args(argv)
    try:
        report = lint(Path(args.root))
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.report:
        path = Path(args.report)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
