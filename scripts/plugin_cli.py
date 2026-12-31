# -*- coding: utf-8 -*-
"""CLI 包装：不依赖 PYTHONPATH 也能调用 plugin/tools/tool 子命令。"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.cli import main  # noqa: E402

raise SystemExit(main())
