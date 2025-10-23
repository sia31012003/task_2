"""
    Handles uploading Parquet files from a local folder to a specified S3 bucket path.
"""

import boto3
import json
import os
import logging

from constants import get_latest_timestamp, get_parquet_chunk_dir

"""
    logging Configuration
"""
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s - %(message)s'
)

class S3Uploader:
    def __init__(self, bucket_name, parquet_dir=None, s3_base_path=None):
        self.bucket_name = bucket_name
        self.timestamp = get_latest_timestamp()
        self.parquet_dir = get_parquet_chunk_dir(self.timestamp)

        if not s3_base_path:
            raise ValueError('s3_path is required in config')

        if not s3_base_path.endswith('/'):
            s3_base_path += '/'

        self.s3_base_path = s3_base_path + self.timestamp + '/'
        self.s3 = boto3.client('s3')

    def upload_folder(self):
        """
            Uploading the folder to S3
        """
        try:
            files = [f for f in os.listdir(self.parquet_dir) if f.endswith('.parquet') and self.timestamp in f]
            if not files:
                logging.warning(f"No parquet files found in directory {self.parquet_dir}")
                return

            for file_name in files:
                local_path = os.path.join(self.parquet_dir, file_name)
                s3_key = self.s3_base_path + file_name
                logging.info(f"Uploading {local_path} to s3://{self.bucket_name}/{s3_key}")
                self.s3.upload_file(local_path, self.bucket_name, s3_key)

            logging.info("All parquet chunks uploaded successfully.")
        except Exception as e:
            logging.error(f"Failed to upload parquet folder to S3: {e}")
            raise

# def load_config(config_file: str = 'config.json') -> dict:
#     try:
#         with open(config_file, 'r') as f:
#             config = json.load(f)
#         logging.info("Config loaded successfully.")
#         return config
#     except FileNotFoundError:
#         logging.error(f"Config file {config_file} not found.")
#         raise
#     except json.JSONDecodeError:
#         logging.error(f"Config file {config_file} contains invalid JSON.")
#         raise

# if __name__ == "__main__":
#     config = load_config()

#     uploader = S3Uploader(
#         bucket_name=config['bucket_name'],
#         s3_base_path=config.get('s3_path')  
#     )
#     uploader.upload_folder()
