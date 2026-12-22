"""YAML 测试数据加载工具，实现测试数据与测试脚本分离（数据驱动）。"""

from pathlib import Path
from typing import Any

import yaml

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_yaml(filename: str) -> Any:
    """从 data/ 目录加载 YAML 文件。"""
    file_path = DATA_DIR / filename
    if not file_path.exists():
        raise FileNotFoundError(f"测试数据文件不存在: {file_path}")
    with file_path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)
