import os
from dotenv import load_dotenv
from rds_importer import RDSImporter

# Load environment variables from .env file
load_dotenv()

# Get the database connection URI
# db_url = os.getenv("DATABASE_URI")
# print(f"DATABASE_URI: {db_url}")


db_user = os.getenv("DB_USER")
db_password = os.getenv("DB_PASSWORD")
db_host = os.getenv("DB_HOST")
db_name = os.getenv("DB_NAME")
db_port = os.getenv("DB_PORT")

db_url = f"mysql+pymysql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"

print(f"DB_USER: {db_user}")
print(f"DB_PASSWORD: {db_password}")
print(f"DB_HOST: {db_host}")
print(f"DB_NAME: {db_name}")
print(f"DB_PORT: {db_port}")
print(f"DATABASE_URI: {db_url}")

# Check if the environment variable is set correctly
if not db_url:
    print("Database connection string is not set in the environment variables.")
    exit(1)

# Specify the directory where your Parquet files are stored
parquet_dir = "parquet_chunks"  # Make sure this directory contains your Parquet files

# Create an instance of RDSImporter
rds_importer = RDSImporter(db_url=db_url, table_name="emp_siya", parquet_dir=parquet_dir)

# Try to import the data from Parquet to RDS
rds_importer.import_parquet_chunks()
