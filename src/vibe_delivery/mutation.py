# -*- coding: utf-8 -*-
"""源码级变异测试：把实现改坏，跑同一套测试，测试失败才算杀死。"""

from __future__ import annotations

import importlib.util
import io
import sys
import tempfile
import unittest
from pathlib import Path


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def run_mutation(root: Path, cfg: dict) -> dict:
    target = root / cfg["target_module"]
    test_path = root / cfg["test_module"]
    module_name = cfg.get("module_name", target.stem)
    original = target.read_text(encoding="utf-8")
    test_module_name = f"vibe_mutation_tests_{abs(hash(cfg['test_module'])) % 100000}"

    results = []
    saved_path = list(sys.path)
    saved_modules = {k: sys.modules.get(k) for k in (module_name, test_module_name)}
    sys.path.insert(0, str(target.parent))
    try:
        for mutant in cfg.get("mutants", []):
            entry = {
                "id": mutant["id"],
                "description": mutant["description"],
                "waiver": mutant.get("waiver"),
                "status": "error",
                "detail": "",
            }
            if mutant["old"] not in original:
                entry["detail"] = "变异锚点未在源码中找到"
                results.append(entry)
                continue
            mutated = original.replace(mutant["old"], mutant["new"], 1)
            try:
                with tempfile.TemporaryDirectory() as tmp:
                    tmp_module = Path(tmp) / f"{module_name}.py"
                    tmp_module.write_text(mutated, encoding="utf-8")
                    sys.modules.pop(module_name, None)
                    _load_module(module_name, tmp_module)
                    sys.modules.pop(test_module_name, None)
                    tests = _load_module(test_module_name, test_path)
                    suite = unittest.defaultTestLoader.loadTestsFromModule(tests)
                    stream = io.StringIO()
                    outcome = unittest.TextTestRunner(stream=stream, verbosity=0).run(suite)
                    failed = bool(outcome.failures or outcome.errors)
                    entry["status"] = "killed" if failed else "survived"
                    entry["detail"] = (stream.getvalue().strip().splitlines() or ["no output"])[-1][:160]
            except Exception as exc:  # noqa: BLE001 - 记录变异运行失败，不吞掉
                entry["status"] = "error"
                entry["detail"] = f"{type(exc).__name__}: {exc}"[:200]
            finally:
                sys.modules.pop(module_name, None)
                sys.modules.pop(test_module_name, None)
            results.append(entry)
    finally:
        sys.path[:] = saved_path
        for name, module in saved_modules.items():
            if module is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = module

    total = len(results)
    killed = sum(1 for r in results if r["status"] == "killed")
    survived = sum(1 for r in results if r["status"] == "survived")
    errors = sum(1 for r in results if r["status"] == "error")
    return {
        "total": total,
        "killed": killed,
        "survived": survived,
        "errors": errors,
        "score": round(killed / total, 3) if total else 0.0,
        "results": results,
    }
