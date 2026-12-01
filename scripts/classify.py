# -*- coding: utf-8 -*-
"""计算示例变更的分级（只读）。"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main(["classify", *sys.argv[1:]]))
