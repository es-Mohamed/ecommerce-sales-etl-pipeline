import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from pathlib import Path
import sys

# So we can read from config.py file
sys.path.append(str(Path(__file__).resolve().parent.parent.parent))
from config import RAW_DATA_DIR

def generate_mock_sales(num_orders=1000):
    """function to generate mock sales data based on the products we have in market_products.csv"""
    
    products_file = RAW_DATA_DIR / "market_products.csv"
    
    if not products_file.exists():
        print(f"Error: Products file not found at {products_file}")
        return
        
    # 1. read the products data to get product names and prices
    products_df = pd.read_csv(products_file)
    
    # be sure to convert market_price to numeric and handle any non-numeric values
    products_df['market_price'] = pd.to_numeric(products_df['market_price'], errors='coerce')
    products_df.loc[products_df['market_price'] <= 0, 'market_price'] = np.nan  # remove any non-positive prices

    # drop any products that don't have a valid price, since we can't sell them
    products_df = products_df.dropna(subset=['market_price'])
    
    # 2. generate random sales data
    orders = []
    
    # generate random order dates within the last year
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365)
    
    # list of mock customers (id, name)
    customers = [
        (101, 'Mohamed Mady'), (102, 'Ahmed Ali'), (103, 'Sara Sayed'), 
        (104, 'Mahmoud Hassan'), (105, 'Nour El Din'), (106, 'Fatma Youssef'), (107, 'Hassan Kamal'), (108, 'Youssef Salah'),
        (109, 'Amr El Sayed'), (110, 'Dina Farouk'), (111, 'Omar Khaled'), (112, 'Laila Nasser'), (113, 'Khaled Mostafa'), (114, 'Mona Samir'), (115, 'Tamer Adel'), (116, 'Rania Hossam'),
        (117, 'Adel Fathy'), (118, 'Salma Gamal'), (119, 'Mostafa Yassin'), (120, 'Reem El Shazly')
    ]
    
    print(f"Generating {num_orders} random orders...")
    
    for order_id in range(1, num_orders + 1):
        # choice a random product from the products dataframe
        random_product = products_df.sample(1).iloc[0]
        
        # choice a random customer from the customers list
        customer = random.choice(customers)
        
        #  generate a random order date within the last year
        random_days = random.randint(0, 365)
        order_date = start_date + timedelta(days=random_days, hours=random.randint(0, 23))
        
        # generate a random quantity with a bias towards smaller quantities
        quantity = np.random.choice([1, 2, 3, 5], p=[0.7, 0.2, 0.08, 0.02])
        
        # append the order to the list
        orders.append({
            'order_id': f"ORD-{order_id:04d}",
            'customer_id': customer[0],
            'customer_name': customer[1],
            'product_name': random_product['product_name'],
            'unit_price': random_product['market_price'],
            'rating': random_product['rating'],
            'quantity': quantity,
            'order_date': order_date.strftime('%Y-%m-%d %H:%M:%S')
        })
        
    # 3. convert the list of orders to a DataFrame
    sales_df = pd.DataFrame(orders)
    
    # sort the sales data by order date
    sales_df = sales_df.sort_values('order_date')
    
    # save the generated sales data to a CSV file 
    output_file = RAW_DATA_DIR / "sales_data.csv"
    sales_df.to_csv(output_file, index=False)
    
    print(f"Successfully generated {len(sales_df)} orders.")
    print(f"Saved to: {output_file}")
    
    return sales_df

if __name__ == "__main__":
    generate_mock_sales(1000)