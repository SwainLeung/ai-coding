# -*- coding: utf-8 -*-
"""账本与门禁的通用数据结构。"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass
class Finding:
    gate: str
    severity: str  # fail | warn | info
    risk: str  # 高 | 中 | 低
    title: str
    detail: str
    fix: str
    owner: str
    evidence: str
    source: str = "gate"  # gate | workbook | adoption
    sheet: str = ""

    def as_dict(self) -> dict:
        return asdict(self)


@dataclass
class GateResult:
    gate_id: str
    layer: str
    name: str
    status: str  # pass | warn | fail
    cost_seconds: int
    blocking: bool
    detail: str = ""
    findings: list[Finding] = field(default_factory=list)

    def as_dict(self) -> dict:
        data = asdict(self)
        data["findings"] = [f.as_dict() for f in self.findings]
        return data


def worst_status(statuses: list[str]) -> str:
    order = {"pass": 0, "skip": 0, "warn": 1, "fail": 2}
    worst = "pass"
    for status in statuses:
        if order.get(status, 0) > order[worst]:
            worst = status
    return worst
