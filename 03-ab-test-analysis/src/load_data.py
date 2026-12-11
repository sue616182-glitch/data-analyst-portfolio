"""数据加载与实验分组构造。"""
import pandas as pd

from src import config


def load_data() -> pd.DataFrame:
    """读取 Hillstrom 邮件营销实验数据，构造实验组标记。"""
    df = pd.read_csv(config.RAW_DATA)
    df["treatment"] = df["segment"].isin(config.TREATMENT_LABELS).astype(int)
    df["group"] = df["segment"].map(
        {**{k: "邮件组" for k in config.TREATMENT_LABELS}, config.CONTROL_LABEL: "对照组"}
    )
    return df
