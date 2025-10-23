"""
Defines abstract and concrete classes for importing data to S3 or RDS.
"""


from abc import ABC, abstractmethod

from s3_upload import S3Uploader
from rds_importer import RDSImporter
from constants import get_latest_timestamp, get_parquet_chunk_dir

timestamp = get_latest_timestamp()
parquet_dir = get_parquet_chunk_dir(timestamp)

#Abstract Base Class
class DataImporter(ABC):
    @abstractmethod
    def import_data(self):
        pass

#S3 Importer
class S3Importer(DataImporter):
    def __init__(self, config):
        self.uploader = S3Uploader(
            bucket_name=config['bucket_name'],
            parquet_dir=parquet_dir,
            s3_base_path=config['s3_path']
        )

    def import_data(self):
        self.uploader.upload_folder()

#RDS Importer
class RDSDataImporter(DataImporter):
    def __init__(self, config):
        self.importer = RDSImporter(
            db_url=config['db_url'],
            table_name=config.get('table_name', 'emp_siya'),
            parquet_dir=parquet_dir
        )

    def import_data(self):
        self.importer.import_parquet_chunks()

class ImporterFactory:
    @staticmethod
    def get_importer(import_type, config) -> DataImporter:
        import_type = import_type.upper()

        if import_type == 'S3':
            return S3Importer(config)
        elif import_type == 'RDS':
            return RDSDataImporter(config)
        else:
            raise ValueError(f"Invalid import_type: {import_type}. Must be 'S3' or 'RDS'")
