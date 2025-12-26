"""
Fixed Data Analyzer for clean_sales.csv
"""

import pandas as pd
import json
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns
import os

class FixedDataAnalyzer:
    def __init__(self):
        self.data_dir = Path('data')
        self.clean_data_path = self.data_dir / 'clean_sales.csv'
        
    def load_data(self):
        """Load and display basic information about clean data"""
        print("📊 Loading clean sales data...")
        
        try:
            df = pd.read_csv(self.clean_data_path)
            print(f"✅ Successfully loaded {len(df)} rows, {len(df.columns)} columns")
            
            # Convert date to datetime
            df['date'] = pd.to_datetime(df['date'])
            
            # Add weekday column if not exists
            if 'weekday' not in df.columns:
                df['weekday'] = df['date'].dt.day_name()
            
            return df
            
        except FileNotFoundError:
            print(f"❌ File not found: {self.clean_data_path}")
            return None
    
    def analyze_columns(self, df):
        """Detailed analysis of each column"""
        print("\n" + "="*60)
        print("COLUMN ANALYSIS")
        print("="*60)
        
        analysis = {}
        
        for column in df.columns:
            print(f"\n📈 Column: {column}")
            print(f"   Type: {df[column].dtype}")
            print(f"   Unique values: {df[column].nunique()}")
            print(f"   Missing values: {df[column].isnull().sum()} ({df[column].isnull().mean():.1%})")
            
            if pd.api.types.is_numeric_dtype(df[column]):
                print(f"   Min: {df[column].min():.2f}")
                print(f"   Max: {df[column].max():.2f}")
                print(f"   Mean: {df[column].mean():.2f}")
                print(f"   Median: {df[column].median():.2f}")
            
            if df[column].dtype == 'object' or df[column].nunique() < 20:
                print(f"   Top values:")
                value_counts = df[column].value_counts().head(5)
                for val, count in value_counts.items():
                    print(f"     {val}: {count} ({count/len(df):.1%})")
            
            analysis[column] = {
                'dtype': str(df[column].dtype),
                'unique_count': df[column].nunique(),
                'missing_count': int(df[column].isnull().sum()),
                'missing_percentage': float(df[column].isnull().mean())
            }
        
        # Save analysis to JSON
        with open('data/analysis_report.json', 'w') as f:
            json.dump(analysis, f, indent=2)
        
        return analysis
    
    def create_summary_report(self, df):
        """Create business summary report - FIXED VERSION"""
        print("\n" + "="*60)
        print("BUSINESS SUMMARY REPORT")
        print("="*60)
        
        summary = {
            'total_revenue': float(df['revenue'].sum()),
            'total_orders': int(df['order_id'].nunique()),
            'total_quantity': int(df['quantity'].sum()),
            'average_order_value': float(df['revenue'].mean()),
            'date_range': {
                'start': str(df['date'].min().date()),
                'end': str(df['date'].max().date()),
                'days': (df['date'].max() - df['date'].min()).days + 1
            },
            'top_products': df.groupby('product')['revenue'].sum().nlargest(5).to_dict(),
            'top_categories': df.groupby('category')['revenue'].sum().nlargest(3).to_dict(),
            'top_regions': df.groupby('region')['revenue'].sum().nlargest(4).to_dict(),
        }
        
        # Add weekday analysis if weekday column exists
        if 'weekday' in df.columns:
            summary['revenue_by_weekday'] = df.groupby('weekday')['revenue'].sum().to_dict()
        
        # Print summary
        print(f"\n💰 Total Revenue: ${summary['total_revenue']:,.2f}")
        print(f"📦 Total Orders: {summary['total_orders']:,}")
        print(f"🛒 Total Quantity Sold: {summary['total_quantity']:,}")
        print(f"🎯 Average Order Value: ${summary['average_order_value']:,.2f}")
        
        print(f"\n📅 Date Range: {summary['date_range']['start']} to {summary['date_range']['end']}")
        print(f"   ({summary['date_range']['days']} days)")
        
        print("\n🏆 Top 5 Products by Revenue:")
        for product, revenue in summary['top_products'].items():
            print(f"   {product}: ${revenue:,.2f}")
        
        print("\n🏷️ Top Categories by Revenue:")
        for category, revenue in summary['top_categories'].items():
            print(f"   {category}: ${revenue:,.2f} ({revenue/summary['total_revenue']:.1%})")
        
        print("\n🌍 Regional Revenue:")
        for region, revenue in summary['top_regions'].items():
            print(f"   {region}: ${revenue:,.2f} ({revenue/summary['total_revenue']:.1%})")
        
        # Save summary
        with open('data/summary_report.json', 'w') as f:
            json.dump(summary, f, indent=2)
        
        return summary
    
    def create_visualizations(self, df):
        """Create basic visualizations of the data"""
        print("\n" + "="*60)
        print("CREATING VISUALIZATIONS")
        print("="*60)
        
        # Create visualization directory
        viz_dir = Path('visualizations')
        viz_dir.mkdir(exist_ok=True)
        
        # Set style
        plt.style.use('seaborn-v0_8-darkgrid')
        sns.set_palette("husl")
        
        # 1. Revenue Trend
        plt.figure(figsize=(12, 6))
        daily_revenue = df.groupby('date')['revenue'].sum()
        plt.plot(daily_revenue.index, daily_revenue.values)
        plt.title('Daily Revenue Trend', fontsize=16, fontweight='bold')
        plt.xlabel('Date')
        plt.ylabel('Revenue ($)')
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(viz_dir / 'revenue_trend.png', dpi=300, bbox_inches='tight')
        print("✅ Created: revenue_trend.png")
        plt.close()
        
        # 2. Revenue by Category
        plt.figure(figsize=(10, 6))
        category_revenue = df.groupby('category')['revenue'].sum().sort_values(ascending=True)
        plt.barh(category_revenue.index, category_revenue.values)
        plt.title('Revenue by Category', fontsize=16, fontweight='bold')
        plt.xlabel('Revenue ($)')
        for i, v in enumerate(category_revenue.values):
            plt.text(v, i, f'${v:,.0f}', va='center')
        plt.tight_layout()
        plt.savefig(viz_dir / 'revenue_by_category.png', dpi=300, bbox_inches='tight')
        print("✅ Created: revenue_by_category.png")
        plt.close()
        
        # 3. Revenue by Region
        plt.figure(figsize=(10, 6))
        region_revenue = df.groupby('region')['revenue'].sum()
        colors = plt.cm.Set3(range(len(region_revenue)))
        plt.pie(region_revenue.values, labels=region_revenue.index, autopct='%1.1f%%', 
                colors=colors, startangle=90)
        plt.title('Revenue Distribution by Region', fontsize=16, fontweight='bold')
        plt.tight_layout()
        plt.savefig(viz_dir / 'revenue_by_region.png', dpi=300, bbox_inches='tight')
        print("✅ Created: revenue_by_region.png")
        plt.close()
        
        # 4. Top Products
        plt.figure(figsize=(12, 6))
        top_products = df.groupby('product')['revenue'].sum().nlargest(10).sort_values(ascending=True)
        plt.barh(top_products.index, top_products.values)
        plt.title('Top Products by Revenue', fontsize=16, fontweight='bold')
        plt.xlabel('Revenue ($)')
        for i, v in enumerate(top_products.values):
            plt.text(v, i, f'${v:,.0f}', va='center')
        plt.tight_layout()
        plt.savefig(viz_dir / 'top_products.png', dpi=300, bbox_inches='tight')
        print("✅ Created: top_products.png")
        plt.close()
        
        # 5. Weekday Analysis (if weekday column exists)
        if 'weekday' in df.columns:
            weekday_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            weekday_revenue = df.groupby('weekday')['revenue'].sum()
            weekday_revenue = weekday_revenue.reindex(weekday_order, fill_value=0)
            
            plt.figure(figsize=(10, 6))
            plt.plot(weekday_revenue.index, weekday_revenue.values, marker='o', linewidth=2)
            plt.title('Revenue by Day of Week', fontsize=16, fontweight='bold')
            plt.xlabel('Day of Week')
            plt.ylabel('Revenue ($)')
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            plt.savefig(viz_dir / 'revenue_by_weekday.png', dpi=300, bbox_inches='tight')
            print("✅ Created: revenue_by_weekday.png")
            plt.close()
        
        print(f"\n📁 Visualizations saved to: {viz_dir}/")
    
    def export_for_power_bi(self, df):
        """Prepare additional tables for Power BI data model"""
        print("\n" + "="*60)
        print("PREPARING DATA FOR POWER BI")
        print("="*60)
        
        # Create dimension tables
        print("\nCreating dimension tables...")
        
        # 1. Date Dimension (Star Schema)
        date_dim = pd.DataFrame({'date': pd.date_range(
            start=df['date'].min(),
            end=df['date'].max(),
            freq='D'
        )})
        
        date_dim['date_key'] = date_dim['date'].dt.strftime('%Y%m%d')
        date_dim['year'] = date_dim['date'].dt.year
        date_dim['quarter'] = date_dim['date'].dt.quarter
        date_dim['month'] = date_dim['date'].dt.month
        date_dim['month_name'] = date_dim['date'].dt.strftime('%B')
        date_dim['week'] = date_dim['date'].dt.isocalendar().week
        date_dim['day'] = date_dim['date'].dt.day
        date_dim['weekday'] = date_dim['date'].dt.day_name()
        date_dim['is_weekend'] = date_dim['weekday'].isin(['Saturday', 'Sunday'])
        
        # 2. Product Dimension
        product_dim = df[['product', 'category']].drop_duplicates().reset_index(drop=True)
        product_dim['product_id'] = range(1, len(product_dim) + 1)
        
        # 3. Region Dimension
        region_dim = pd.DataFrame({
            'region': df['region'].unique(),
            'region_id': range(1, len(df['region'].unique()) + 1)
        })
        
        # Save dimension tables
        date_dim.to_csv('data/dim_date.csv', index=False)
        product_dim.to_csv('data/dim_product.csv', index=False)
        region_dim.to_csv('data/dim_region.csv', index=False)
        
        print(f"✅ Created: dim_date.csv ({len(date_dim)} rows)")
        print(f"✅ Created: dim_product.csv ({len(product_dim)} rows)")
        print(f"✅ Created: dim_region.csv ({len(region_dim)} rows)")
        
        # Create fact table with foreign keys
        print("\nCreating fact table...")
        
        fact_sales = df.copy()
        
        # Add foreign keys
        fact_sales['date_key'] = fact_sales['date'].dt.strftime('%Y%m%d')
        
        # Merge product IDs
        fact_sales = fact_sales.merge(
            product_dim[['product', 'product_id']],
            on='product',
            how='left'
        )
        
        # Merge region IDs
        fact_sales = fact_sales.merge(
            region_dim[['region', 'region_id']],
            on='region',
            how='left'
        )
        
        # Select final columns
        fact_columns = [
            'order_id', 'date_key', 'product_id', 'region_id',
            'quantity', 'price', 'discount', 'revenue'
        ]
        
        fact_sales = fact_sales[fact_columns]
        fact_sales.to_csv('data/fact_sales.csv', index=False)
        
        print(f"✅ Created: fact_sales.csv ({len(fact_sales)} rows)")
        
        # Create relationships diagram
        relationships = {
            "tables": [
                {"name": "dim_date", "primary_key": "date_key"},
                {"name": "dim_product", "primary_key": "product_id"},
                {"name": "dim_region", "primary_key": "region_id"},
                {"name": "fact_sales", "foreign_keys": [
                    {"column": "date_key", "references": "dim_date.date_key"},
                    {"column": "product_id", "references": "dim_product.product_id"},
                    {"column": "region_id", "references": "dim_region.region_id"}
                ]}
            ]
        }
        
        with open('data/data_model.json', 'w') as f:
            json.dump(relationships, f, indent=2)
        
        print("\n📊 Data model prepared for Power BI star schema")
        print("   Use dim_* tables for dimensions and fact_sales for measures")
    
    def run_full_analysis(self):
        """Run complete analysis"""
        print("🔍 STARTING DATA ANALYSIS")
        print("="*60)
        
        df = self.load_data()
        if df is not None:
            self.analyze_columns(df)
            self.create_summary_report(df)
            self.create_visualizations(df)
            self.export_for_power_bi(df)
            
            print("\n" + "="*60)
            print("🎉 ANALYSIS COMPLETE!")
            print("="*60)
            print("\n📁 Generated files:")
            print("   data/analysis_report.json")
            print("   data/summary_report.json")
            print("   data/dim_*.csv (dimension tables)")
            print("   data/fact_sales.csv (fact table)")
            print("   visualizations/*.png (charts)")
            print("\n🚀 Ready for Power BI dashboard creation!")

if __name__ == "__main__":
    # Check if matplotlib is installed
    try:
        import matplotlib
        analyzer = FixedDataAnalyzer()
        analyzer.run_full_analysis()
    except ImportError:
        print("❌ matplotlib is not installed!")
        print("\n📦 Please install it using:")
        print("   pip install matplotlib seaborn")
        print("\n💡 Or run the analysis without visualizations:")
        print("   python quick_analysis.py")