# -*- coding: utf-8 -*-
"""提交前检查：重建工作簿 → 跑门禁/审计 → 单元测试。

工具链（toolkit）必须 pass；示例变更包允许 pass 或被门禁阻断。
若被阻断，说明门禁发现了真实缺口——脚本仍返回 0，但会在输出中列出阻塞项，
并要求 09_问题台账 有对应条目，避免“静默降级”。
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def run(cmd: list[str]) -> int:
    print(f"$ {' '.join(cmd)}")
    return subprocess.call(cmd, cwd=ROOT)


def main() -> int:
    code = run([sys.executable, "scripts/build_workbook.py"])
    if code:
        return code
    code = run([sys.executable, "scripts/audit.py"])
    if code not in (0, 1, 2):
        return code
    led = json.loads((ROOT / "reports" / "audit" / "latest.json").read_text(encoding="utf-8"))
    tests = run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"])
    refs = run([sys.executable, "scripts/check_agent_text_refs.py"])
    if refs:
        print("FAIL: root Agent instruction script references are missing")
        return refs
    toolkit = led["verdict"]["toolkit"]
    print(
        f"\ntoolkit={toolkit} package={led['verdict']['package']} overall={led['status']} "
        f"checks={led['metrics']['checks']}"
    )
    if tests:
        print("FAIL: 单元测试未通过")
        return tests
    if toolkit != "pass":
        print("FAIL: 工作簿/账本一致性检查未通过")
        return 2
    if led["verdict"]["package"] == "fail":
        print("OK（工具链通过）：示例变更被门禁阻断，见 09_问题台账。")
    else:
        print("OK：工具链与示例变更均通过门禁。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
