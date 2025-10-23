"""
    Dynamically imports employee data from either S3 or RDS,
"""

import argparse
import logging
import json
from data_importer import ImporterFactory
from dotenv import load_dotenv
import os

"""
    logging Configuration
"""
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s - %(message)s'
)

def load_config(config_file='config.json'):
    load_dotenv()  
    
    try:
        with open(config_file, 'r') as f:
            config = json.load(f)
    except FileNotFoundError:
        logging.warning(f"Config file '{config_file}' not found. Using empty config.")
        config = {}

    # Optional: override sensitive values from env
    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")
    db_host = os.getenv("DB_HOST")
    db_name = os.getenv("DB_NAME")
    db_port = os.getenv("DB_PORT")

    db_url = f"mysql+pymysql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"

    config['db_url'] = db_url
    return config

def main():
    parser = argparse.ArgumentParser(description="Dynamic Importer using Factory Pattern")
    parser.add_argument('--import_type', choices=['S3', 'RDS'], required=True, help="Choose 'S3' or 'RDS'")
    parser.add_argument('--config_file', default='config.json', help="Path to config JSON")

    args = parser.parse_args()
    config = load_config(args.config_file)

    importer = ImporterFactory.get_importer(args.import_type, config)
    importer.import_data()

if __name__ == '__main__':
    main()
