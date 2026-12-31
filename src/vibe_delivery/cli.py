# -*- coding: utf-8 -*-
"""命令行：build / audit / show / list / classify。退出码 0=PASS 1=WARN 2=FAIL。"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import inventory, ledger as ledger_mod, status as status_mod, workbook
from .constants import ROOT
from .package import DEFAULT_CHANGE, load_context
from .tiers import compute_tier


def _print(obj) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=2, default=str))


def cmd_build(args) -> int:
    path = workbook.build(ROOT, args.out)
    print(f"workbook: {path}")
    return 0


def cmd_audit(args) -> int:
    led = ledger_mod.run_audit(ROOT)
    path = ledger_mod.write_ledger(ROOT, led)
    if not args.no_status:
        status_mod.write_status(ROOT, led)
    m = led["metrics"]
    print(
        f"{led['status'].upper()}  run={led['run_id']}  sheets={m['sheets']}  checks={m['checks']}  "
        f"gates={m['gate_pass']}pass/{m['gate_warn']}warn/{m['gate_fail']}fail  "
        f"issues={m['issues']}  mutation={m['mutation_score']}"
    )
    print(f"ledger: {path}")
    for item in led["findings"]:
        print(f"  [{item['severity']:4}] {item.get('gate', '')}: {item['title']}")
    return {"pass": 0, "warn": 1, "fail": 2}[led["status"]]


def cmd_show(args) -> int:
    path = ROOT / "reports" / "audit" / "latest.json"
    if not path.is_file():
        print("no ledger yet; run audit", file=sys.stderr)
        return 2
    led = json.loads(path.read_text(encoding="utf-8"))
    _print(
        {
            "run_id": led["run_id"],
            "status": led["status"],
            "verdict": led["verdict"],
            "metrics": led["metrics"],
            "findings": [f["title"] for f in led["findings"]],
        }
    )
    return 0


def cmd_list(args) -> int:
    gates = inventory.load_json(ROOT / "config" / "gates.json")["gates"]
    for g in gates:
        print(f"{g['id']:12} {g['layer']:7} {g['cost_seconds']:>4}s  {'、'.join(g['tiers']):10} {g['name']}")
    return 0


def cmd_classify(args) -> int:
    ctx = load_context(ROOT, args.change or DEFAULT_CHANGE)
    tier, reasons = compute_tier(ctx["manifest"], ctx["tiers_cfg"])
    _print(
        {
            "change_id": ctx["manifest"]["id"],
            "declared_tier": ctx["manifest"]["declared_tier"],
            "computed_tier": tier,
            "downgrade": tier != ctx["manifest"]["declared_tier"],
            "signals": ctx["manifest"].get("signals", []),
            "files": ctx["manifest"].get("files", []),
            "diff_lines": ctx["manifest"].get("diff_lines", 0),
            "reasons": reasons,
        }
    )
    return 0


def _plugin_host():
    from .plugin_host import PluginHost

    return PluginHost(ROOT).load()


def cmd_plugins(args) -> int:
    from .plugin_host import PluginError

    try:
        host = _plugin_host()
        if getattr(args, "enable", None):
            host.enable(args.enable)
        elif getattr(args, "disable", None):
            host.disable(args.disable)
        plugins = host.list_plugins()
    except PluginError as exc:
        print(f"plugin error: {exc}", file=sys.stderr)
        return 2
    _print(plugins)
    return 0


def cmd_tools(args) -> int:
    _print(_plugin_host().list_tools())
    return 0


def cmd_tool(args) -> int:
    from .plugin_host import PluginError

    try:
        host = _plugin_host()
        tool = next((t for t in host.list_tools() if t["name"] == args.name), None)
        if tool is None:
            print(f"tool error: unknown or disabled tool: {args.name}", file=sys.stderr)
            return 2
        if tool.get("danger") == "write" and not args.approve:
            print(f"tool error: {args.name} is a write tool; pass --approve", file=sys.stderr)
            return 2
        raw = Path(args.args_file).read_text(encoding="utf-8-sig") if getattr(args, "args_file", None) else (args.args or "{}")
        result = host.call_tool(args.name, json.loads(raw))
    except (PluginError, json.JSONDecodeError) as exc:
        print(f"tool error: {exc}", file=sys.stderr)
        return 2
    _print(result)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="vibe-delivery", description="VibeDelivery 分层方法论门禁")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("build", help="重建 Excel 盘点工作簿")
    p.add_argument("--out", default=None)
    p.set_defaults(func=cmd_build)

    p = sub.add_parser("audit", help="跑门禁 + 审计工作簿 + 写账本/STATUS/dashboard")
    p.add_argument("--no-status", action="store_true", help="只写账本，不更新 STATUS/dashboard")
    p.set_defaults(func=cmd_audit)

    p = sub.add_parser("show", help="查看最新账本摘要")
    p.set_defaults(func=cmd_show)

    p = sub.add_parser("list", help="列出门禁注册表")
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("classify", help="计算变更分级")
    p.add_argument("--change", default=None)
    p.set_defaults(func=cmd_classify)

    p = sub.add_parser("plugins", help="列出/启用/停用插件")
    p.add_argument("--enable", default=None)
    p.add_argument("--disable", default=None)
    p.set_defaults(func=cmd_plugins)

    p = sub.add_parser("tools", help="列出模型可调用的工具（JSON Schema）")
    p.set_defaults(func=cmd_tools)

    p = sub.add_parser("tool", help="调用一个工具")
    p.add_argument("name")
    p.add_argument("--args", default="{}")
    p.add_argument("--args-file", default=None)
    p.add_argument("--approve", action="store_true")
    p.set_defaults(func=cmd_tool)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
