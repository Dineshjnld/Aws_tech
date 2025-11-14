<!-- Use this file to provide workspace-specific custom instructions to Copilot. For more details, visit https://code.visualstudio.com/docs/copilot/copilot-customization#_use-a-githubcopilotinstructionsmd-file -->

# BFS Document Intelligence Project - Copilot Instructions

This is an AI-powered document intelligence platform for Banking and Financial Services (BFS) loan processing. The system uses AWS AI services to automate document processing, classification, and fraud detection.

## Project Context

### Technology Stack
- **Backend**: Python Flask REST API
- **AI Services**: AWS Textract, Comprehend, Bedrock
- **Database**: MongoDB for document storage, Redis for caching
- **Frontend**: Bootstrap-based web dashboard with Chart.js
- **Storage**: Amazon S3 for document files

### Key Components
1. **Document Processor** (`src/services/document_processor.py`): Handles document upload, OCR with Textract, and data extraction
2. **AI Analyzer** (`src/services/ai_analyzer.py`): Uses Bedrock for document analysis, summarization, and insights
3. **Fraud Detector** (`src/services/fraud_detector.py`): ML-based fraud detection and risk scoring
4. **Database Manager** (`src/utils/database.py`): MongoDB operations with Redis caching
5. **Web Dashboard** (`templates/dashboard.html`): Interactive loan officer interface

### Document Types Supported
- Income Certificates
- Bank Statements  
- Identity Proofs (PAN, Aadhar, Passport)
- Tax Returns (ITR)
- Property Documents
- Loan Applications

## Coding Guidelines

### API Development
- Use Flask with structured error handling via `ResponseHandler`
- Implement comprehensive logging with structlog
- Follow RESTful conventions for endpoints
- Include input validation for all user inputs
- Return consistent JSON response format

### AWS Integration
- Use boto3 clients with proper credential management
- Implement retry logic for AWS API calls
- Handle AWS service limits and throttling
- Store documents in S3 with organized prefix structure

### Database Operations
- Use MongoDB for document metadata and processing results
- Implement Redis caching for frequently accessed data
- Create proper indexes for query performance
- Include created_at/updated_at timestamps

### Frontend Development
- Use Bootstrap 5 for responsive design
- Implement Chart.js for data visualizations
- Follow progressive enhancement principles
- Include proper error handling and user feedback

### Security Considerations
- Validate all file uploads (format, size, content)
- Sanitize user inputs to prevent injection attacks
- Implement proper authentication and authorization
- Log security-relevant events

### Code Style
- Follow PEP 8 for Python code formatting
- Use type hints for function parameters and returns
- Include comprehensive docstrings for all classes and methods
- Write unit tests for core functionality
- Use meaningful variable and function names

## AWS Services Usage Patterns

### Amazon Textract
- Use `analyze_document` with FORMS and TABLES features
- Handle multi-page documents properly
- Parse confidence scores for quality assessment
- Extract both text and structured data

### Amazon Comprehend
- Use for entity detection and classification
- Implement language detection for multi-language support
- Handle confidence thresholds appropriately

### Amazon Bedrock
- Use Claude v2 for document summarization
- Implement proper prompt engineering
- Handle token limits and rate limiting
- Parse structured responses effectively

## Common Patterns

### Error Handling
```python
try:
    # AWS API call or processing
    result = process_document()
    logger.info("Processing successful", document_id=doc_id)
    return result
except Exception as e:
    logger.error("Processing failed", document_id=doc_id, error=str(e))
    raise
```

### Database Operations
```python
# Always include timestamps and error handling
document_data.update({
    'created_at': datetime.now(),
    'updated_at': datetime.now(),
    'status': 'processed'
})
```

### API Responses
```python
# Use ResponseHandler for consistent responses
return response_handler.success({
    "document_id": document_id,
    "status": "processed",
    "data": result
})
```

## Testing Guidelines
- Write unit tests for all service classes
- Mock AWS service calls in tests
- Include integration tests for API endpoints
- Test error conditions and edge cases
- Maintain good test coverage (>80%)

## Performance Optimization
- Use Redis caching for frequently accessed data
- Implement async processing for heavy operations
- Optimize database queries with proper indexing
- Handle large files efficiently with streaming

When working on this project, prioritize security, scalability, and maintainability. Focus on creating robust, production-ready code that can handle the demands of a financial services environment.
