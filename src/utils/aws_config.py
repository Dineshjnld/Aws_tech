"""
AWS Configuration Management
"""
import os
import boto3
from typing import Optional
import structlog

logger = structlog.get_logger()

class AWSConfig:
    def __init__(self):
        self.region = os.getenv('AWS_REGION', 'us-east-1')
        self.access_key = os.getenv('AWS_ACCESS_KEY_ID')
        self.secret_key = os.getenv('AWS_SECRET_ACCESS_KEY')
        self.s3_bucket = os.getenv('S3_BUCKET_NAME')
        
        # Validate configuration
        if not all([self.access_key, self.secret_key, self.s3_bucket]):
            logger.warning("AWS credentials or S3 bucket not fully configured")
    
    def get_session(self) -> boto3.Session:
        """Get AWS session with configured credentials"""
        return boto3.Session(
            aws_access_key_id=self.access_key,
            aws_secret_access_key=self.secret_key,
            region_name=self.region
        )
    
    def get_client(self, service_name: str):
        """Get AWS service client"""
        return boto3.client(
            service_name,
            region_name=self.region,
            aws_access_key_id=self.access_key,
            aws_secret_access_key=self.secret_key
        )
