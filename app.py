"""
AI-Powered Document Intelligence for BFS Loan Processing
Main application entry point
"""
import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv
import structlog

from src.services.document_processor import DocumentProcessor
from src.services.ai_analyzer import AIAnalyzer
from src.services.fraud_detector import FraudDetector
from src.utils.database import DatabaseManager
from src.utils.response_handler import ResponseHandler

# Load environment variables
load_dotenv()

# Configure structured logging
logger = structlog.get_logger()

# Initialize Flask app
app = Flask(__name__)
CORS(app)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
app.config['MAX_CONTENT_LENGTH'] = int(os.getenv('MAX_FILE_SIZE_MB', 50)) * 1024 * 1024

# Initialize services
document_processor = DocumentProcessor()
ai_analyzer = AIAnalyzer()
fraud_detector = FraudDetector()
db_manager = DatabaseManager()
response_handler = ResponseHandler()

@app.route('/')
def index():
    """Serve main dashboard"""
    return app.send_static_file('dashboard.html')

@app.route('/architecture')
def architecture():
    """Serve architecture visualization page"""
    return send_from_directory('docs', 'architecture_visualization.html')

@app.route('/interactive-architecture')
def interactive_architecture():
    """Serve interactive architecture visualization page"""
    return send_from_directory('docs', 'interactive_architecture.html')

@app.route('/presentation')
def presentation():
    """Serve presentation deck"""
    return send_from_directory('docs', 'presentation_deck.html')

@app.route('/visualizations')
def visualizations():
    """Serve visualization hub index"""
    return send_from_directory('docs', 'index.html')

@app.route('/architecture-pro')
def architecture_professional():
    """Serve professional architecture documentation"""
    return send_from_directory('docs', 'architecture_professional.html')

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "BFS Document Intelligence"})

@app.route('/api/document/upload', methods=['POST'])
def upload_document():
    """Upload and process loan document"""
    try:
        if 'file' not in request.files:
            return response_handler.error("No file provided", 400)
        
        file = request.files['file']
        if file.filename == '':
            return response_handler.error("No file selected", 400)
        
        # Validate file format
        if not document_processor.is_valid_format(file.filename):
            return response_handler.error("Unsupported file format", 400)
        
        # Process document
        result = document_processor.process_document(file)
        
        # Store in database
        document_id = db_manager.store_document_result(result)
        
        logger.info("Document processed successfully", document_id=document_id)
        
        return response_handler.success({
            "document_id": document_id,
            "status": "processed",
            "classification": result.get("classification"),
            "extracted_data": result.get("extracted_data"),
            "confidence_score": result.get("confidence_score")
        })
        
    except Exception as e:
        logger.error("Document processing failed", error=str(e))
        return response_handler.error(f"Processing failed: {str(e)}", 500)

@app.route('/api/document/analyze/<document_id>', methods=['GET'])
def analyze_document(document_id):
    """Analyze document with AI services"""
    try:
        # Retrieve document data
        document_data = db_manager.get_document(document_id)
        if not document_data:
            return response_handler.error("Document not found", 404)
        
        # AI analysis
        analysis_result = ai_analyzer.analyze_document(document_data)
        
        # Fraud detection
        fraud_score = fraud_detector.calculate_risk_score(document_data)
        
        # Update database
        db_manager.update_analysis(document_id, analysis_result, fraud_score)
        
        return response_handler.success({
            "document_id": document_id,
            "analysis": analysis_result,
            "fraud_score": fraud_score,
            "risk_level": fraud_detector.get_risk_level(fraud_score)
        })
        
    except Exception as e:
        logger.error("Document analysis failed", document_id=document_id, error=str(e))
        return response_handler.error(f"Analysis failed: {str(e)}", 500)

@app.route('/api/documents/search', methods=['POST'])
def search_documents():
    """Search documents with natural language query"""
    try:
        data = request.get_json()
        query = data.get('query', '')
        
        if not query:
            return response_handler.error("Query is required", 400)
        
        # Use AI to understand and search
        search_results = ai_analyzer.semantic_search(query)
        
        return response_handler.success({
            "query": query,
            "results": search_results,
            "total_count": len(search_results)
        })
        
    except Exception as e:
        logger.error("Document search failed", error=str(e))
        return response_handler.error(f"Search failed: {str(e)}", 500)

@app.route('/api/dashboard/stats', methods=['GET'])
def get_dashboard_stats():
    """Get dashboard statistics"""
    try:
        stats = db_manager.get_processing_stats()
        return response_handler.success(stats)
        
    except Exception as e:
        logger.error("Failed to get dashboard stats", error=str(e))
        return response_handler.error(f"Stats retrieval failed: {str(e)}", 500)

@app.route('/api/loan/validate', methods=['POST'])
def validate_loan_application():
    """Validate complete loan application"""
    try:
        data = request.get_json()
        application_id = data.get('application_id')
        
        if not application_id:
            return response_handler.error("Application ID is required", 400)
        
        # Get all documents for the application
        documents = db_manager.get_application_documents(application_id)
        
        # Validate completeness and consistency
        validation_result = ai_analyzer.validate_loan_application(documents)
        
        return response_handler.success({
            "application_id": application_id,
            "validation": validation_result,
            "recommendation": validation_result.get("recommendation"),
            "missing_documents": validation_result.get("missing_documents", [])
        })
        
    except Exception as e:
        logger.error("Loan validation failed", application_id=application_id, error=str(e))
        return response_handler.error(f"Validation failed: {str(e)}", 500)

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    
    logger.info("Starting BFS Document Intelligence Service", port=port, debug=debug)
    app.run(host='0.0.0.0', port=port, debug=debug)
