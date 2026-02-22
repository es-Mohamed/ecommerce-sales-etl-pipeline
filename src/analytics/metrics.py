import pandas as pd

def monthly_sales(df: pd.DataFrame, date_col='order_date', value_col='total_price') -> pd.DataFrame:
    df = df.copy()
    df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
    df = df.dropna(subset=[date_col])
    
    # Extract month and year from the date column to create a 'month' column
    df['month'] = df[date_col].dt.to_period('M')
    
    # Group by the 'month' column and sum the values in the value_col
    result = df.groupby('month')[value_col].sum().reset_index()
    
    #  Convert 'month' back to string format for better readability
    result['month'] = result['month'].astype(str)
    
    return result

def peak_hours_sales(df: pd.DataFrame) -> pd.DataFrame:
    """metrics to find peak sales hours by day of week and hour of day."""
    df = df.copy()
    
    if 'day_of_week' in df.columns and 'order_hour' in df.columns:
        # Group by day of week and hour, then sum total_price to find peak hours
        result = df.groupby(['day_of_week', 'order_hour'])['total_price'].sum().reset_index()
        
        # Sort by total_price to find the peak hours
        result = result.sort_values(by='total_price', ascending=False)
        return result
        
    return pd.DataFrame()

def sales_by_day_of_week(df: pd.DataFrame) -> pd.DataFrame:
    """metric to find total sales by day of week."""
    df = df.copy()
    if 'day_of_week' in df.columns and 'total_price' in df.columns:

        # Group by day of week and sum total_price to find total sales by day
        result = df.groupby('day_of_week')['total_price'].sum().reset_index()

        # Sort by total_price to find the day with highest sales
        result = result.sort_values(by='total_price', ascending=False)
        return result
    
    return pd.DataFrame()