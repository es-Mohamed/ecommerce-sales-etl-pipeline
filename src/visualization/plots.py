import matplotlib.pyplot as plt
import sys
from pathlib import Path

# To get the path of the reports folder from config.py
sys.path.append(str(Path(__file__).resolve().parent.parent.parent))
from config import REPORTS_DIR

def plot_monthly_sales(df, month_col='month', value_col='total_price', filename='monthly_sales_chart.png'):
    plt.figure(figsize=(10,6))
    
    # We'll make a nice Bar chart
    plt.bar(df[month_col].astype(str), df[value_col], color='skyblue', edgecolor='black')
    
    plt.title('Total Sales Per Month', fontsize=16)
    plt.xlabel('Month', fontsize=12)
    plt.ylabel('Total Sales ($)', fontsize=12)
    plt.xticks(rotation=45)
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()
    
    # save the plot to the reports directory
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    
    # save the plot to the reports directory
    save_path = REPORTS_DIR / filename
    plt.savefig(save_path)
    plt.close() # close the plot to free up memory
    print(f"Plot saved successfully to {save_path}")

def plot_peak_hours(df, filename='peak_hours_chart.png'):
    # We'll take only the top 10 times so the chart isn't crowded
    top_10 = df.head(10).copy()
    
    # Merge day and hour into one column to write them on the chart (e.g.: Friday - 02:00 PM)
    top_10['time_label'] = top_10['day_of_week'] + " - " + top_10['order_hour']
    
    plt.figure(figsize=(12, 6))
    plt.bar(top_10['time_label'], top_10['total_price'], color='coral', edgecolor='black')
    
    plt.title('Top 10 Busiest Days & Hours', fontsize=16)
    plt.xlabel('Day & Time', fontsize=12)
    plt.ylabel('Total Sales ($)', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()
    
    save_path = REPORTS_DIR / filename
    plt.savefig(save_path)
    plt.close()
    print(f"✅ Peak hours plot saved successfully to {save_path}")

def plot_sales_pie_chart(df, filename='sales_by_day_pie_chart.png'):
    """Draw a pie chart for sales share"""
    
    plt.figure(figsize=(8, 8)) # Make the image square so the circle comes out right
    
    # The data
    labels = df['day_of_week']
    sizes = df['total_price']
    # Distinct colors
    colors = plt.cm.Pastel1(range(len(df)))
    # Move the largest slice a little for distinction (Explode)
    explode = [0.05 if i == 0 else 0 for i in range(len(df))]

    # Draw the Pie
    # autopct='%1.1f%%' -> This is to write the percentage on each slice
    plt.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%',
            startangle=90, explode=explode, shadow=True)
            
    plt.title('Sales Share by Day of Week', fontsize=16)
    plt.tight_layout()
    
    save_path = REPORTS_DIR / filename
    plt.savefig(save_path)
    plt.close()
    print(f"✅ Pie chart saved successfully to {save_path}")