import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

print("Creating sample sales data...")

# Create realistic data
products = ['Laptop', 'Mouse', 'Keyboard', 'Monitor', 'Headphones']
categories = ['Electronics', 'Accessories']
regions = ['North', 'South', 'East', 'West']

# Generate 90 days of data
data = []
start_date = datetime.now() - timedelta(days=90)

for day in range(90):
    current_date = start_date + timedelta(days=day)
    
    # Generate 50-100 sales per day
    for _ in range(random.randint(50, 100)):
        product = random.choice(products)
        category = random.choice(categories)
        region = random.choice(regions)
        quantity = random.randint(1, 3)
        price = random.uniform(20, 1500)
        
        # Add some discounts occasionally
        if random.random() > 0.8:  # 20% chance of discount
            discount = random.uniform(0.1, 0.3)
        else:
            discount = 0
            
        revenue = quantity * price * (1 - discount)
        
        data.append({
            'order_id': f"ORD{day}{random.randint(1000, 9999)}",
            'date': current_date.strftime('%Y-%m-%d'),
            'product': product,
            'category': category,
            'region': region,
            'quantity': quantity,
            'price': round(price, 2),
            'discount': round(discount, 2),
            'revenue': round(revenue, 2)
        })

# Create DataFrame
df = pd.DataFrame(data)

# Save to CSV
df.to_csv('data/clean_sales.csv', index=False)

print(f"✅ Created clean_sales.csv with {len(df)} records")
print(f"📅 Date range: {df['date'].min()} to {df['date'].max()}")
print(f"💰 Total Revenue: ${df['revenue'].sum():,.2f}")
print(f"📦 Total Orders: {df['order_id'].nunique()}")
print(f"📁 File saved to: data/clean_sales.csv")