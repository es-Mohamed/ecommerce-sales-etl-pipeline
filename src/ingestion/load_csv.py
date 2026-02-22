import pandas as pd
from pathlib import Path


def load_csv(path: str | Path) -> pd.DataFrame:
    """Load a CSV into a DataFrame with safe defaults."""
    return pd.read_csv(path)
