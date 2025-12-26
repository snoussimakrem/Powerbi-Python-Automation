import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_sales_data(days=30):
    """Generate realistic sales data"""
    
    products = ['Laptop', 'Mouse', 'Keyboard', 'Monitor', 'Headphones']
    categories = ['Electronics', 'Accessories', 'Peripherals']
    regions = ['North', 'South', 'East', 'West']
    
    dates = []
    for i in range(days):
        date = datetime.now() - timedelta(days=i)
        dates.append(date)
    
    data = []
    for date in dates:
        for _ in range(random.randint(50, 150)):  # Daily transactions
            product = random.choice(products)
            category = random.choice(categories)
            region = random.choice(regions)
            quantity = random.randint(1, 5)
            price = random.uniform(20, 1500)
            discount = random.uniform(0, 0.3) if random.random() > 0.7 else 0
            
            # Simulate seasonality
            weekday_factor = 1.2 if date.weekday() < 5 else 0.8  # Weekends slower
            month_factor = 1.1 if date.month in [11, 12] else 1.0  # Holiday season
            
            revenue = quantity * price * (1 - discount) * weekday_factor * month_factor
            
            data.append({
                'order_id': f"ORD{random.randint(10000, 99999)}",
                'date': date.strftime('%Y-%m-%d'),
                'product': product,
                'category': category,
                'region': region,
                'quantity': quantity,
                'price': round(price, 2),
                'discount': round(discount, 2),
                'revenue': round(revenue, 2)
            })
    
    df = pd.DataFrame(data)
    df['date'] = pd.to_datetime(df['date'])
    
    return df

if __name__ == "__main__":
    df = generate_sales_data(90)  # 90 days of data
    df.to_csv('data/raw_sales.csv', index=False)
    print(f"Generated {len(df)} records")
    print(df.head())