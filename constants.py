import logging
from datetime import date

NUM_ROWS = 1_000_000
MIN_SALARY = 10_000
MAX_SALARY = 99_000
START_DATE = date(2023, 1, 1)
CHUNK_SIZE = 200_000  # Rows per Excel file
TIMESTAMP_FORMAT = '%Y-%m-%d_%H.%M.%S'
TIMESTAMP_FILE = 'latest_run.txt'
MAX_RECORDS = 10000

def get_latest_timestamp():
        try:
            with open('latest_run.txt', 'r') as f:
                timestamp = f.read().strip()
            return timestamp
        except Exception as e:
            logging.error(f'Error reading timestamp: {e}')
            raise

# Dynamic Path Builders
def get_data_chunk_dir(timestamp: str) -> str:
    return f"data_chunks/{timestamp}"

def get_parquet_chunk_dir(timestamp: str) -> str:
    return f"parquet_chunks/{timestamp}"