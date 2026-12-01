# -*- coding: utf-8 -*-
"""重建 Excel 盘点工作簿。"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery import workbook  # noqa: E402


def main() -> int:
    path = workbook.build(ROOT)
    print(f"workbook: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
