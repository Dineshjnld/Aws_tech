"""
File Validation Utilities
"""
import os
from typing import List
import structlog

logger = structlog.get_logger()

class FileValidator:
    def __init__(self):
        self.supported_formats = os.getenv('SUPPORTED_FORMATS', 'pdf,jpg,jpeg,png,tiff').split(',')
        self.max_file_size_mb = int(os.getenv('MAX_FILE_SIZE_MB', 50))
    
    def is_valid_format(self, filename: str) -> bool:
        """Check if file format is supported"""
        if not filename:
            return False
        
        extension = filename.lower().split('.')[-1]
        return extension in self.supported_formats
    
    def is_valid_size(self, file_size_bytes: int) -> bool:
        """Check if file size is within limits"""
        max_size_bytes = self.max_file_size_mb * 1024 * 1024
        return file_size_bytes <= max_size_bytes
    
    def validate_file(self, filename: str, file_size_bytes: int) -> dict:
        """Comprehensive file validation"""
        validation_result = {
            'valid': True,
            'errors': []
        }
        
        if not self.is_valid_format(filename):
            validation_result['valid'] = False
            validation_result['errors'].append(f"Unsupported format. Supported: {', '.join(self.supported_formats)}")
        
        if not self.is_valid_size(file_size_bytes):
            validation_result['valid'] = False 
            validation_result['errors'].append(f"File too large. Maximum size: {self.max_file_size_mb}MB")
        
        return validation_result
