"""项目路径与全局配置。"""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DATA_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DATA_DIR = BASE_DIR / "data" / "processed"
FIG_DIR = BASE_DIR / "outputs" / "figures"

# 原始数据文件名（支持 .csv / .xlsx），放到 data/raw 后修改此处即可
RAW_DATA_FILE = "online_retail_II.xlsx"

RANDOM_STATE = 42
