from src.extract import fetch_rates
from src.validate import validate_records
from src.transform import transform_records
from src.database import load_rates, export_rates_to_csv
from src.config import START_DATE, END_DATE

def run_pipeline():
    print("\n=== CURRENCY EXCHANGE RATE ETL PIPELINE ===")
    print(f"Period: {START_DATE} to {END_DATE}")
    raw = fetch_rates()
    valid = validate_records(raw)
    clean = transform_records(valid)
    load_rates(clean)
    export_rates_to_csv()
    print("\nETL pipeline completed successfully.")
    return clean

if __name__ == "__main__":
    run_pipeline()
