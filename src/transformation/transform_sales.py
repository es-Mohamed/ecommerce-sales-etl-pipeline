import pandas as pd


def transform_sales(df: pd.DataFrame) -> pd.DataFrame:
    """Example transform: ensure datetime and compute total price column if not present."""
    df = df.copy()
    if 'order_date' in df.columns:
        df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')
        df['day_of_week'] = df['order_date'].dt.day_name() #  Monday, Tuesday...
        df['order_hour'] = df['order_date'].dt.strftime('%I:00 %p') # 12:00 PM, 01:00 AM...


    if 'quantity' in df.columns and 'unit_price' in df.columns and 'total_price' not in df.columns:
        df['total_price'] = df['quantity'] * df['unit_price']

        df['order_category'] = df['total_price'].apply(
            lambda x: 'High Value' if x >= 80 else 'Normal'
        )
    return df
