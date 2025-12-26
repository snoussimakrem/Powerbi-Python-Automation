#!/usr/bin/env python3
"""
One-click runner for the ETL Pipeline
Usage: python run.py [--schedule]
"""

import argparse
from src.etl_pipeline import SalesETLPipeline
from src.automate import main as schedule_main
import sys

def main():
    parser = argparse.ArgumentParser(description='ETL Pipeline Runner')
    parser.add_argument('--schedule', action='store_true', 
                       help='Run in scheduled mode (continuous)')
    parser.add_argument('--generate', action='store_true',
                       help='Generate sample data first')
    
    args = parser.parse_args()
    
    if args.generate:
        print("Generating sample data...")
        from src.data_generator import generate_sales_data
        df = generate_sales_data(90)
        df.to_csv('data/raw_sales.csv', index=False)
        print(f"Generated {len(df)} records")
    
    if args.schedule:
        # Run in scheduled mode
        schedule_main()
    else:
        # Run once
        print("Running ETL Pipeline once...")
        pipeline = SalesETLPipeline()
        success = pipeline.run()
        
        if success:
            print("\n✅ ETL completed successfully!")
            print("📊 Check 'data/clean_sales.csv' for results")
            print("📈 Open 'sales_dashboard.pbix' in Power BI")
        else:
            print("\n❌ ETL failed")
            sys.exit(1)

if __name__ == "__main__":
    main()