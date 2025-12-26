import schedule
import time
from datetime import datetime
from etl_pipeline import SalesETLPipeline
import logging

def run_etl_job():
    """Main job function"""
    print(f"\n{'='*60}")
    print(f"Running ETL Job: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}")
    
    pipeline = SalesETLPipeline()
    success = pipeline.run()
    
    if success:
        print("✅ Job completed successfully")
    else:
        print("❌ Job failed - check logs")
    
    return success

def main():
    """Main scheduling function"""
    print("🚀 Automated ETL Pipeline Scheduler")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    # Schedule jobs
    schedule.every().day.at("08:00").do(run_etl_job)  # Daily at 8 AM
    schedule.every().day.at("14:00").do(run_etl_job)  # Daily at 2 PM
    schedule.every().day.at("20:00").do(run_etl_job)  # Daily at 8 PM
    
    # Run immediately on start
    run_etl_job()
    
    print("\n⏰ Scheduled Jobs:")
    for job in schedule.jobs:
        print(f"  - {job}")
    
    print("\n📊 Scheduler is running. Press Ctrl+C to stop.\n")
    
    # Keep the script running
    while True:
        schedule.run_pending()
        time.sleep(60)  # Check every minute

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Scheduler stopped by user")