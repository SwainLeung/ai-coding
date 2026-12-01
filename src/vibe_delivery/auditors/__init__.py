# -*- coding: utf-8 -*-
"""13 张工作表各一个 auditor 模块，registry 按 sheets.json 顺序编排。"""

from . import (
    change_packages,
    cost_risk,
    dictionary,
    gate_matrix,
    issues,
    method_stack,
    metrics,
    oracle_mutation,
    overview,
    roadmap,
    roles,
    tiers,
    traceability,
)

MODULES = {
    "overview": overview,
    "method_stack": method_stack,
    "gate_matrix": gate_matrix,
    "tiers": tiers,
    "change_packages": change_packages,
    "traceability": traceability,
    "oracle_mutation": oracle_mutation,
    "cost_risk": cost_risk,
    "roadmap": roadmap,
    "issues": issues,
    "roles": roles,
    "metrics": metrics,
    "dictionary": dictionary,
}
