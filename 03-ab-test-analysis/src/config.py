"""项目路径与全局配置。"""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DATA = BASE_DIR / "data" / "raw" / "hillstrom.csv"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
FIG_DIR = BASE_DIR / "outputs" / "figures"

# 实验组：收到邮件；对照组：未收到邮件
TREATMENT_LABELS = ["Mens E-Mail", "Womens E-Mail"]
CONTROL_LABEL = "No E-Mail"

# 主转化目标与次要目标
PRIMARY_TARGET = "visit"
SECONDARY_TARGETS = ["conversion", "spend"]
