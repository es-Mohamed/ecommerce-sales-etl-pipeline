import pandas as pd


def clean_orders(df: pd.DataFrame) -> pd.DataFrame:
    """Minimal cleaning: drop exact duplicate rows and normalize column names."""
    df = df.copy()
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    df = df.drop_duplicates()

    # Drop rows with missing values in critical columns, if they exist
    critical_cols = ['order_id', 'product_name', 'quantity', 'unit_price']
    existing_critical = [col for col in critical_cols if col in df.columns]
    df = df.dropna(subset=existing_critical)

    # Additional cleaning rules based on column presence
    if 'quantity' in df.columns:
        df = df[df['quantity'] > 0] 
        
    if 'unit_price' in df.columns:
        df = df[df['unit_price'] >= 0]

    return df
