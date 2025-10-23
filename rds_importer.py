"""
    Imports employee data from local Parquet files into a MySQL (RDS) table.
"""

import os
import pandas as pd
from sqlalchemy import create_engine, Table, Column, Integer, String, Date, MetaData, text
import logging
from constants import get_latest_timestamp, get_parquet_chunk_dir,MAX_RECORDS

"""
    logging Configuration
"""
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s - %(message)s'
)

class RDSImporter:
    def __init__(self, db_url, table_name='emp_siya', parquet_dir=None):
        self.db_url = db_url
        self.table_name = table_name

        if parquet_dir is None:
            timestamp = get_latest_timestamp()
            parquet_dir = get_parquet_chunk_dir(timestamp)
        self.parquet_dir = parquet_dir

        self.engine = create_engine(self.db_url)
        self.metadata = MetaData()
        self.table = self.define_table()
        self.metadata.create_all(self.engine)  

    def define_table(self):
        return Table(
            self.table_name, self.metadata,
            Column('emp_id', String(20), primary_key=True),
            Column('name', String(100), nullable=False),
            Column('salary', Integer, nullable=False),
            Column('salary_date', Date, nullable=False)
        )

    def table_has_data(self):
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text(f"SELECT COUNT(*) FROM {self.table_name}"))
                count = result.scalar()  
                return count > 0
        except Exception as e:
            logging.error(f"Error checking data existence in table '{self.table_name}': {e}")
            return False

    def import_parquet_chunks(self,max_records=MAX_RECORDS):
        if self.table_has_data():
            logging.info(f"Table '{self.table_name}' already has data. Skipping import.")
            return

        try:
            files = sorted([f for f in os.listdir(self.parquet_dir) if f.endswith('.parquet')])
        except FileNotFoundError:
            logging.error(f"Directory '{self.parquet_dir}' does not exist.")
            return

        if not files:
            logging.warning(f"No Parquet files found in directory '{self.parquet_dir}'.")
            return

        total_inserted = 0
        for file in files:
            path = os.path.join(self.parquet_dir, file)
            logging.info(f"Reading data from {path}")
            try:
                df = pd.read_parquet(path)

                if df.empty:
                    logging.warning(f"{file} is empty. Skipping.")
                    continue
                
                remaining = max_records - total_inserted
                if remaining <= 0:
                    logging.info(f"Already inserted {max_records} rows. Stopping.")
                    break

                df = df.head(remaining)  

                with self.engine.begin() as conn:
                    conn.execute(self.table.insert(), df.to_dict(orient='records'))

                logging.info(f"Inserted {len(df)} rows from {file}")
                total_inserted += len(df)

                inserted_count = len(df)
                logging.info(f"Inserted {inserted_count} rows from {file} (Total: {total_inserted})")

                if total_inserted >= max_records:
                    logging.info(f"Reached the maximum limit of {max_records} rows.")
                    break
                
            except Exception as e:
                logging.error(f"Failed to insert data from {file}: {e}")

        logging.info(f"Total {total_inserted:,} rows imported from Parquet chunks.")
