import sys
from pathlib import Path
import pandas as pd
from datetime import timedelta

# Airflow imports
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.utils.dates import days_ago

# --- 1. Path Configuration (Crucial to avoid import conflicts) ---
# Allow Airflow to locate the 'src' directory and 'config.py' from anywhere
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

# Import configurations and core project functions
from config import RAW_DATA_DIR, PROCESSED_DATA_DIR
from src.ingestion.generate_sales import generate_mock_sales
from src.cleaning.clean_data import clean_orders
from src.transformation.transform_sales import transform_sales
from src.analytics.metrics import monthly_sales, peak_hours_sales, sales_by_day_of_week
from src.visualization.plots import plot_monthly_sales, plot_peak_hours, plot_sales_pie_chart
from src.storage.save_to_db import save_df_to_sql

# =====================================================================
# --- 2. Define Wrapper Functions (for disk-based data transfer) ---
# =====================================================================

def _extract_data():
    """Task 1: Generate mock sales and save to RAW_DATA_DIR"""
    print("Starting Extraction...")
    generate_mock_sales(num_orders=1000)
    print("✅ Extraction completed.")

def _clean_data():
    """Task 2: Read raw data -> Clean -> Save intermediate checkpoint"""
    print("Starting Cleaning...")
    df_raw = pd.read_csv(RAW_DATA_DIR / "sales_data.csv")
    df_clean = clean_orders(df_raw)
    
    # Save checkpoint after cleaning
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    df_clean.to_csv(PROCESSED_DATA_DIR / "cleaned_sales.csv", index=False)
    print("✅ Cleaning completed.")

def _transform_data():
    """Task 3: Read cleaned data -> Transform (Feature Engineering) -> Save final data"""
    print("Starting Transformation...")
    df_clean = pd.read_csv(PROCESSED_DATA_DIR / "cleaned_sales.csv")
    df_transformed = transform_sales(df_clean)
    
    # This is the core dataset upon which all downstream analytics will be built
    df_transformed.to_csv(PROCESSED_DATA_DIR / "processed_sales.csv", index=False)
    print("✅ Transformation completed.")

def _calculate_metrics():
    """Task 4: Calculate 3 metrics reports and save them into separate files"""
    print("Starting Analytics...")
    df_transformed = pd.read_csv(PROCESSED_DATA_DIR / "processed_sales.csv")
    
    # Report 1: Monthly Revenue
    df_monthly = monthly_sales(df_transformed)
    df_monthly.to_csv(PROCESSED_DATA_DIR / "monthly_revenue.csv", index=False)
    
    # Report 2: Peak Hours
    df_peak = peak_hours_sales(df_transformed)
    df_peak.to_csv(PROCESSED_DATA_DIR / "peak_hours_revenue.csv", index=False)
    
    # Report 3: Sales Share by Day of Week
    df_day = sales_by_day_of_week(df_transformed)
    df_day.to_csv(PROCESSED_DATA_DIR / "sales_by_day.csv", index=False)
    
    print("✅ Metrics calculated and saved.")

def _visualize_data():
    """Task 5: Read metric reports and generate visual charts"""
    print("Starting Visualization...")
    df_monthly = pd.read_csv(PROCESSED_DATA_DIR / "monthly_revenue.csv")
    df_peak = pd.read_csv(PROCESSED_DATA_DIR / "peak_hours_revenue.csv")
    df_day = pd.read_csv(PROCESSED_DATA_DIR / "sales_by_day.csv")
    
    plot_monthly_sales(df_monthly, filename='monthly_sales_chart.png')
    plot_peak_hours(df_peak, filename='peak_hours_chart.png')
    plot_sales_pie_chart(df_day, filename='sales_by_day_pie_chart.png')
    print("✅ Visualizations generated.")

def _store_in_db():
    """Task 6: Save all processed data and metrics into the SQLite database"""
    print("Starting Database Storage...")
    df_transformed = pd.read_csv(PROCESSED_DATA_DIR / "processed_sales.csv")
    df_monthly = pd.read_csv(PROCESSED_DATA_DIR / "monthly_revenue.csv")
    df_peak = pd.read_csv(PROCESSED_DATA_DIR / "peak_hours_revenue.csv")
    df_day = pd.read_csv(PROCESSED_DATA_DIR / "sales_by_day.csv")
    
    save_df_to_sql(df_transformed, table_name='sales_data', if_exists='replace')
    save_df_to_sql(df_monthly, table_name='monthly_revenue', if_exists='replace')
    save_df_to_sql(df_peak, table_name='peak_hours_revenue', if_exists='replace')
    save_df_to_sql(df_day, table_name='daily_sales_share', if_exists='replace')
    print("✅ Storage completed.")

# =====================================================================
# --- 3. DAG Configuration ---
# =====================================================================
default_args = {
    'owner': 'mohamed_mady',
    'depends_on_past': False,  # Allow runs even if the previous day failed
    'retries': 1,              # Retry once on failure
    'retry_delay': timedelta(minutes=2),
}

with DAG(
    dag_id='enterprise_sales_analytics_pipeline',
    default_args=default_args,
    description='Automated ETL pipeline for Sales Analytics',
    schedule_interval='@daily', # Run once a day
    start_date=days_ago(1),
    catchup=False,
    tags=['sales', 'analytics', 'etl', 'production'],
) as dag:

    # --- 4. Define Airflow Tasks ---
    t_extract = PythonOperator(task_id='1_extract_data', python_callable=_extract_data)
    t_clean = PythonOperator(task_id='2_clean_data', python_callable=_clean_data)
    t_transform = PythonOperator(task_id='3_transform_data', python_callable=_transform_data)
    t_metrics = PythonOperator(task_id='4_calculate_metrics', python_callable=_calculate_metrics)
    t_visualize = PythonOperator(task_id='5_visualize_data', python_callable=_visualize_data)
    t_store = PythonOperator(task_id='6_store_in_db', python_callable=_store_in_db)

    # --- 5. Pipeline Flow & Dependencies ---
    
    # Sequential tasks (must execute strictly in order)
    t_extract >> t_clean >> t_transform >> t_metrics 
    
    # Parallel tasks (Visualization and Storage can run concurrently after metrics)
    t_metrics >> [t_visualize, t_store]