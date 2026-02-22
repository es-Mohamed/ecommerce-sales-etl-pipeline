from pathlib import Path
import sys

# Ensure Python can see the main project path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from config import RAW_DATA_DIR, PROCESSED_DATA_DIR

# Import all functions in the project using the correct path (src.)
from src.ingestion.generate_sales import generate_mock_sales
from src.ingestion.load_csv import load_csv
from src.cleaning.clean_data import clean_orders
from src.transformation.transform_sales import transform_sales
from src.analytics.metrics import monthly_sales, peak_hours_sales, sales_by_day_of_week
from src.visualization.plots import plot_monthly_sales, plot_peak_hours, plot_sales_pie_chart
from src.storage.save_to_db import save_df_to_sql

def main():
    print("🚀 Starting Sales Analytics Pipeline...")

    # 1. Data generation (Ingestion)
    print("\n[1/7] Generating mock sales data...")
    generate_mock_sales(num_orders=1000)
    sales_file = RAW_DATA_DIR / "sales_data.csv"

    # 2. Reading data (Load)
    print("[2/7] Loading raw data...")
    df_raw = load_csv(sales_file)

    # 3. Data cleaning (Cleaning)
    print("[3/7] Cleaning data...")
    df_clean = clean_orders(df_raw)

    # 4. Data transformation (Transformation)
    print("[4/7] Transforming data (calculating totals)...")
    df_transformed = transform_sales(df_clean)
    
    # Save a clean copy in the processed folder
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    processed_file = PROCESSED_DATA_DIR / "processed_sales.csv"
    df_transformed.to_csv(processed_file, index=False)

    # 5. Analysis and statistics (Analytics)
    print("[5/7] Calculating monthly metrics...")
    df_metrics = monthly_sales(df_transformed)
    df_peak_hours = peak_hours_sales(df_transformed)
    df_sales_by_day = sales_by_day_of_week(df_transformed)

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    peak_file = PROCESSED_DATA_DIR / "peak_hours_revenue.csv"
    df_peak_hours.to_csv(peak_file, index=False)
    print(f"✅ Peak hours metrics saved to: {peak_file}")

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    day_file = PROCESSED_DATA_DIR / "sales_by_day.csv"
    df_sales_by_day.to_csv(day_file, index=False)
    print(f"✅ Sales by day metrics saved to: {day_file}")

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    monthly_file = PROCESSED_DATA_DIR / "monthly_revenue.csv"
    df_metrics.to_csv(monthly_file, index=False)
    print(f"Monthly metrics saved to: {monthly_file}")

    # 6. Charting (Visualization)
    print("[6/7] Generating and saving visualizations...")
    plot_monthly_sales(df_metrics, filename='monthly_sales_chart.png')
    plot_peak_hours(df_peak_hours, filename='peak_hours_chart.png')
    plot_sales_pie_chart(df_sales_by_day, filename='sales_by_day_pie_chart.png')

    # 7. Saving to database (Storage)
    print("[7/7] Saving final data to SQLite Database...")
    save_df_to_sql(df_transformed, table_name='sales_data', if_exists='replace')
    save_df_to_sql(df_metrics, table_name='monthly_revenue', if_exists='replace')
    save_df_to_sql(df_peak_hours, table_name='peak_hours_revenue', if_exists='replace')
    save_df_to_sql(df_sales_by_day, table_name='sales_by_day', if_exists='replace')

    print("\n✅ Pipeline finished successfully! All data is cleaned, plotted, and stored.")

if __name__ == "__main__":
    main()