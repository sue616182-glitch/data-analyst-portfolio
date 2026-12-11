"""数据清洗与特征构造。"""
import pandas as pd

from src import config


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """标准化交易数据清洗流程。

    处理步骤：
    1. 去除完全重复记录；
    2. 丢弃缺少客户编号的记录；
    3. 剔除取消订单（发票号以 C 开头）；
    4. 保留数量、单价为正的有效交易；
    5. 解析日期并构造销售额金额（Quantity * UnitPrice）。

    Args:
        df: 原始交易数据。

    Returns:
        清洗后的 DataFrame。
    """
    df = df.copy()

    # 列名统一去空格，避免大小写/空格导致取列失败
    df.columns = [c.strip() for c in df.columns]

    # 1. 去重
    df = df.drop_duplicates()

    # 2. 去掉缺失客户编号
    if "CustomerID" in df.columns:
        df = df.dropna(subset=["CustomerID"])

    # 3. 剔除取消订单（Online Retail 中发票号以 C 开头表示取消）
    if "InvoiceNo" in df.columns:
        df = df[~df["InvoiceNo"].astype(str).str.startswith("C")]

    # 4. 保留正数量、正单价
    df = df[df["Quantity"] > 0]
    df = df[df["UnitPrice"] > 0]

    # 4.5 剔除非商品记录：人工录入项、邮费、坏账/金额调整、样品破损
    desc_upper = df["Description"].astype(str).str.upper()
    non_product = desc_upper.isin(["MANUAL", "POSTAGE", "DOTCOM POSTAGE"])
    non_product |= desc_upper.str.startswith("ADJUSTMENT")
    non_product |= desc_upper.str.contains("ADJUST BAD DEBT|DAMAGES/SAMPLES", regex=True)
    df = df[~non_product]

    # 5. 日期解析 + 金额构造
    if "InvoiceDate" in df.columns:
        df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
        df = df.dropna(subset=["InvoiceDate"])

    df["Amount"] = df["Quantity"] * df["UnitPrice"]

    df = df.reset_index(drop=True)
    print(f"清洗后数据：{df.shape[0]} 行，{df.shape[1]} 列")
    return df


def save_cleaned(df: pd.DataFrame) -> None:
    config.PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    out = config.PROCESSED_DATA_DIR / "cleaned_transactions.csv"
    df.to_csv(out, index=False, encoding="utf-8-sig")
    print(f"清洗结果已保存：{out}")


if __name__ == "__main__":
    from src.load_data import load_raw_data

    raw = load_raw_data()
    cleaned = clean_data(raw)
    save_cleaned(cleaned)
