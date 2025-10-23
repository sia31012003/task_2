"""
    Module to generate employee data and save it into multiple Excel chunks using multiprocessing.
"""

# System imports
import logging
import random
import time
import os
from datetime import date, timedelta, datetime
from multiprocessing import Pool, cpu_count

# External library imports
import pandas as pd
from faker import Faker

# Internal module imports
from constants import (
    NUM_ROWS ,
    MIN_SALARY,
    MAX_SALARY ,
    START_DATE ,
    CHUNK_SIZE ,
    TIMESTAMP_FORMAT ,
    TIMESTAMP_FILE,
    get_data_chunk_dir,
) 

"""
    Logging Configuration
"""
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s - %(message)s'
)

# Global Faker (per process)
_faker = None

def _init_worker():
    """
        Initialize Faker in each process.
    """
    global _faker
    _faker = Faker('en_IN')

def _generate_row(i):
    """
        Generate a single employee record.
    """
    global _faker
    try:
        emp_id = f"ZMX_{i:06d}"
        name = _faker.name()
        salary = random.randint(MIN_SALARY // 1000, MAX_SALARY // 1000) * 1000
        max_days = (date.today() - START_DATE).days
        sal_date = (START_DATE + timedelta(days=random.randint(0, max_days)))

        salary_date = sal_date.strftime('%Y-%m-%d')

        return {
            "emp_id": emp_id,
            "name": name,
            "salary": salary,
            "salary_date": salary_date
        }
    
    except Exception as e:
        logging.error(f"Error generating row {i}: {e}")
        return None

class EmployeeDataGenerator:
    def __init__(self, num_rows=NUM_ROWS):
        if num_rows <= 0:
            raise ValueError("num_rows must be greater than 0")
        self.num_rows = num_rows

    def generate_data(self) -> pd.DataFrame:
        """
            Generate employee data using multiprocessing.
        """
        start_time = time.time()
        logging.info(f"Starting data generation for {self.num_rows:,} rows using multiprocessing...")

        row_indices = list(range(1, self.num_rows + 1))
        num_workers = cpu_count()

        logging.info(f"Using {num_workers} worker processes with chunk size: {CHUNK_SIZE}")

        with Pool(processes=num_workers, initializer=_init_worker) as pool:
            results = pool.map(_generate_row, row_indices, chunksize=CHUNK_SIZE)

        valid_rows = [row for row in results if row]
        elapsed = time.time() - start_time

        logging.info(f"Generated {len(valid_rows):,} rows successfully in {elapsed:.2f} seconds.")
        return pd.DataFrame(valid_rows)


    def save_to_excel_chunks(self, df: pd.DataFrame, chunk_size: int = CHUNK_SIZE):
        """
            Save DataFrame into multiple Excel files with a shared timestamp.
        """
        try:
            start_time = time.time()

            timestamp = datetime.now().strftime(TIMESTAMP_FORMAT)
            base_filename = f'employee_data_{timestamp}'

            output_dir = get_data_chunk_dir(timestamp)
            os.makedirs(output_dir, exist_ok=True)

            # Save timestamp to file
            with open(TIMESTAMP_FILE, 'w') as f:
                f.write(timestamp)
            logging.info(f"Timestamp saved to {TIMESTAMP_FILE}")

            # Split and save in chunks
            total_rows = len(df)
            for i in range(0, total_rows, chunk_size):
                chunk = df.iloc[i:i + chunk_size]
                part_number = (i // chunk_size) + 1
                chunk_filename = os.path.join(output_dir, f'{base_filename}_part{part_number}.xlsx')
                chunk.to_excel(chunk_filename, index=False, engine='xlsxwriter')
                logging.info(f"Excel chunk saved: {chunk_filename}")

            elapsed = time.time() - start_time 
            logging.info(f"All Excel chunks written in {elapsed:.2f} seconds.")
            
        except Exception as e:
            logging.error(f"Error saving Excel chunks: {e}")
            raise

if __name__ == "__main__":
    try:
        generator = EmployeeDataGenerator()
        df = generator.generate_data()

        if df.empty:
            logging.warning("No data generated.")
        else:
            generator.save_to_excel_chunks(df)

    except Exception as e:
        logging.error(f"Unexpected error: {e}")
