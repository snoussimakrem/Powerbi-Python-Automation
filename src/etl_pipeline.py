import pandas as pd
import numpy as np
from datetime import datetime
import logging
import os
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/etl.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class SalesETLPipeline:
    def __init__(self):
        self.data_dir = Path('data')
        self.logs_dir = Path('logs')
        self.setup_directories()
        
    def setup_directories(self):
        """Create necessary directories"""
        self.data_dir.mkdir(exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)
        
    def extract(self):
        """Extract raw data"""
        try:
            logger.info("Extracting raw data...")
            df = pd.read_csv(self.data_dir / 'raw_sales.csv')
            logger.info(f"Extracted {len(df)} records")
            return df
        except FileNotFoundError:
            logger.error("Raw data file not found. Generating sample data...")
            # Generate sample data if file doesn't exist
            from data_generator import generate_sales_data
            df = generate_sales_data(30)
            df.to_csv(self.data_dir / 'raw_sales.csv', index=False)
            return df
    
    def transform(self, df):
        """Clean and transform data"""
        logger.info("Transforming data...")
        
        # Make a copy
        df_transformed = df.copy()
        
        # 1. Handle missing values
        numeric_cols = ['quantity', 'price', 'revenue']
        for col in numeric_cols:
            if col in df_transformed.columns:
                df_transformed[col].fillna(df_transformed[col].median(), inplace=True)
        
        # 2. Convert date
        df_transformed['date'] = pd.to_datetime(df_transformed['date'])
        
        # 3. Add derived columns
        df_transformed['year'] = df_transformed['date'].dt.year
        df_transformed['month'] = df_transformed['date'].dt.month
        df_transformed['day'] = df_transformed['date'].dt.day
        df_transformed['weekday'] = df_transformed['date'].dt.day_name()
        
        # 4. Add quarter
        df_transformed['quarter'] = df_transformed['date'].dt.quarter
        
        # 5. Add revenue category
        df_transformed['revenue_category'] = pd.cut(
            df_transformed['revenue'],
            bins=[0, 100, 500, 1000, float('inf')],
            labels=['Low', 'Medium', 'High', 'Very High']
        )
        
        # 6. Remove outliers (optional)
        Q1 = df_transformed['revenue'].quantile(0.25)
        Q3 = df_transformed['revenue'].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        df_transformed = df_transformed[
            (df_transformed['revenue'] >= lower_bound) & 
            (df_transformed['revenue'] <= upper_bound)
        ]
        
        logger.info(f"Transformed data shape: {df_transformed.shape}")
        return df_transformed
    
    def load(self, df):
        """Save clean data"""
        logger.info("Loading clean data...")
        
        # Save to CSV
        csv_path = self.data_dir / 'clean_sales.csv'
        df.to_csv(csv_path, index=False)
        
        # Save to Excel with multiple sheets
        excel_path = self.data_dir / 'sales_report.xlsx'
        with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='All Sales', index=False)
            
            # Add summary sheet
            summary = df.groupby(['region', 'category']).agg({
                'revenue': 'sum',
                'quantity': 'sum',
                'order_id': 'count'
            }).round(2)
            summary.columns = ['Total Revenue', 'Total Quantity', 'Transaction Count']
            summary.to_excel(writer, sheet_name='Summary')
        
        logger.info(f"Data saved to: {csv_path}")
        logger.info(f"Excel report saved to: {excel_path}")
        
        # Return stats
        return {
            'total_records': len(df),
            'total_revenue': df['revenue'].sum(),
            'avg_order_value': df['revenue'].mean(),
            'unique_products': df['product'].nunique()
        }
    
    def run(self):
        """Execute complete ETL pipeline"""
        logger.info("=" * 50)
        logger.info("Starting ETL Pipeline")
        logger.info("=" * 50)
        
        start_time = datetime.now()
        
        try:
            # ETL Process
            raw_data = self.extract()
            clean_data = self.transform(raw_data)
            stats = self.load(clean_data)
            
            # Calculate execution time
            execution_time = datetime.now() - start_time
            
            logger.info("=" * 50)
            logger.info("ETL Pipeline Completed Successfully")
            logger.info(f"Execution Time: {execution_time}")
            logger.info(f"Statistics: {stats}")
            logger.info("=" * 50)
            
            return True
            
        except Exception as e:
            logger.error(f"ETL Pipeline Failed: {str(e)}")
            return False

if __name__ == "__main__":
    pipeline = SalesETLPipeline()
    pipeline.run()