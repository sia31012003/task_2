"""
    Module to combine multiple Excel chunks and convert them to a single Parquet file.
"""
#System imports
import logging
import os
import glob
import time

# External library imports
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

# Internal file imports
from constants import (
    TIMESTAMP_FILE,
    get_latest_timestamp,
    get_data_chunk_dir,
    get_parquet_chunk_dir
)

"""
    Logging Configuration
"""
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s - %(message)s'
)

class ParquetConverter:
    def __init__(self):
        self.timestamp = get_latest_timestamp()
        self.base_dir = get_data_chunk_dir(self.timestamp)
        self.parquet_dir = get_parquet_chunk_dir(self.timestamp)

    def get_excel_parts(self):
        pattern = os.path.join(self.base_dir,f"employee_data_{self.timestamp}_part*.xlsx")
        files = sorted(glob.glob(pattern))
        if not files:
            raise FileNotFoundError(f"No Excel parts found for timestamp {self.timestamp}")
        return files

    def convert_chunks_to_parquet(self):
        try:
            start_time = time.time()
            part_files = self.get_excel_parts()
            logging.info(f"Found {len(part_files)} Excel parts to combine.")

            os.makedirs(self.parquet_dir, exist_ok=True)

            dfs = [pd.read_excel(file) for file in part_files]
            df = pd.concat(dfs, ignore_index=True)

            for excel_file in part_files:
                logging.info(f"Converting {excel_file} to Parquet")
                df = pd.read_excel(excel_file)
                base_name = os.path.splitext(os.path.basename(excel_file))[0]
                parquet_file = os.path.join(self.parquet_dir, f"{base_name}.parquet")

                table = pa.Table.from_pandas(df)
                pq.write_table(table, parquet_file)
                logging.info(f"Parquet chunk saved: {parquet_file}\n")

            elapsed = time.time() - start_time
            logging.info(f"All Excel chunks converted to Parquet in {elapsed:.2f} seconds.")

            return self.parquet_dir  
    
        except Exception as e:
            logging.error(f"Conversion error: {e}")
            return None

if __name__ == "__main__":
    converter = ParquetConverter()
    converter.convert_chunks_to_parquet()

