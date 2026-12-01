# -*- coding: utf-8 -*-
"""06_真值Oracle与变异：哈希登记、变异结果与存活项必须和账本一致。"""

from __future__ import annotations

from ..constants import load_json
from .base import Checker, SheetView


def audit(view: SheetView, inv: dict) -> tuple[list, int]:
    c = Checker(view)
    truth = load_json("config/truth-oracle.json")
    mutation = inv["mutation"]
    rows = view.rows()
    truth_rows = [r for r in rows if r[1] == "受保护真值"]
    mutant_rows = [r for r in rows if r[1] == "变异体"]
    c.check(len(truth_rows) == len(truth["files"]), "真值行数不符", f"{len(truth_rows)} != {len(truth['files'])}")
    c.check(len(mutant_rows) == len(mutation["results"]), "变异体行数不符", f"{len(mutant_rows)} != {len(mutation['results'])}")
    for row, item in zip(truth_rows, truth["files"]):
        c.check(row[2] == item["path"], f"{item['id']} 路径不符", str(row[2]))
        c.check(str(row[3]).startswith(f"sha256 {item['sha256'][:16]}"), f"{item['id']} 哈希前缀不符", str(row[3]))
        c.check(row[5] == "通过", f"{item['id']} 真值状态不是通过")
        c.check(row[4].split(" / ")[0] == truth["owner"], f"{item['id']} 判定角色不符")
    killed = sum(1 for r in mutation["results"] if r["status"] == "killed")
    survived = sum(1 for r in mutation["results"] if r["status"] == "survived")
    c.check(len([r for r in mutant_rows if r[5] == "杀死"]) == killed, "杀死的变异体数与账本不符")
    c.check(len([r for r in mutant_rows if r[5] == "存活"]) == survived, "存活的变异体数与账本不符")
    c.check(round(killed / max(1, len(mutation["results"])), 3) == mutation["score"], "变异分数计算不一致", f"{killed}/{len(mutation['results'])}")
    issue_ids = {i["id"] for i in inv["issues"]}
    if survived:
        c.check(bool(issue_ids), "存在存活变异体但问题台账为空")
    return c.result()
