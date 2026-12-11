"""数据加载：从 data/raw 读取原始交易数据（支持 csv / xlsx）。

Online Retail II 数据集包含两个 sheet（2009-2010、2010-2011），
读取时合并全部 sheet，并统一列名为脚本内部标准字段。
"""
import pandas as pd

from src import config

# 原始列名 -> 内部标准列名
COLUMN_RENAME = {
    "Invoice": "InvoiceNo",
    "Price": "UnitPrice",
    "Customer ID": "CustomerID",
}


def _standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.rename(columns=COLUMN_RENAME)
    return df


def load_raw_data() -> pd.DataFrame:
    """读取原始数据文件，自动按扩展名解析；xlsx 合并全部 sheet。

    Returns:
        标准化列名后的原始 DataFrame；文件不存在时抛出 FileNotFoundError。
    """
    data_path = config.RAW_DATA_DIR / config.RAW_DATA_FILE
    if not data_path.exists():
        raise FileNotFoundError(
            f"未找到原始数据：{data_path}\n"
            "请将公开数据集（如 UCI Online Retail II）放入 data/raw，"
            "并在 src/config.py 中把 RAW_DATA_FILE 改成对应文件名。"
        )

    if data_path.suffix.lower() in (".xlsx", ".xls"):
        xl = pd.ExcelFile(data_path)
        frames = [pd.read_excel(xl, sheet_name=s) for s in xl.sheet_names]
        df = pd.concat(frames, ignore_index=True)
    else:
        df = pd.read_csv(data_path, encoding="utf-8", encoding_errors="replace")

    df = _standardize_columns(df)
    print(f"已加载原始数据：{df.shape[0]} 行，{df.shape[1]} 列")
    return df


if __name__ == "__main__":
    load_raw_data()
