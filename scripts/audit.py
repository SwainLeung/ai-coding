# -*- coding: utf-8 -*-
"""门禁审计入口：python scripts/audit.py [--no-status]"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main(["audit", *sys.argv[1:]]))
