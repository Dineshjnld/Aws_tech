"""
Response Handler Utilities
"""
from flask import jsonify
from typing import Any, Dict
import structlog

logger = structlog.get_logger()

class ResponseHandler:
    def success(self, data: Any, message: str = "Success") -> Dict[str, Any]:
        """Generate success response"""
        return jsonify({
            "status": "success",
            "message": message,
            "data": data
        })
    
    def error(self, message: str, status_code: int = 500, details: Any = None) -> Dict[str, Any]:
        """Generate error response"""
        response_data = {
            "status": "error",
            "message": message,
            "status_code": status_code
        }
        
        if details:
            response_data["details"] = details
        
        response = jsonify(response_data)
        response.status_code = status_code
        return response
    
    def validation_error(self, errors: list) -> Dict[str, Any]:
        """Generate validation error response"""
        return self.error(
            message="Validation failed",
            status_code=400,
            details={"validation_errors": errors}
        )
