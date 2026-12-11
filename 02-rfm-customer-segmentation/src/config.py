"""项目路径与全局配置。"""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# 输入：项目一清洗后的交易明细
INPUT_DATA = BASE_DIR.parent / "01-ecommerce-sql-analysis" / "data" / "processed" / "cleaned_transactions.csv"

PROCESSED_DIR = BASE_DIR / "data" / "processed"
FIG_DIR = BASE_DIR / "outputs" / "figures"

RANDOM_STATE = 42
