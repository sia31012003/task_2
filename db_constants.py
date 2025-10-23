import os
from sqlalchemy import create_engine

# Use environment variables for sensitive information
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")
DB_PORT = os.getenv("DB_PORT", 3306)  # Default to 3306 if not set

# Construct the database URI
DATABASE_URI = f"mysql+pymysql://{os.getenv("DB_USER")}:{os.getenv("DB_PASSWORD")}@{os.getenv("DB_HOST")}:{os.getenv("DB_PORT", 3306)}/{os.getenv("DB_NAME")}"

# Create engine
engine = create_engine(DATABASE_URI)
