"""
Document Processing Service
Handles document upload, classification, and data extraction using AWS Textract
"""
import os
import boto3
import json
from typing import Dict, Any, List
from PIL import Image
import PyPDF2
import structlog
from io import BytesIO

from ..utils.aws_config import AWSConfig
from ..utils.file_validator import FileValidator

logger = structlog.get_logger()

class DocumentProcessor:
    def __init__(self):
        self.aws_config = AWSConfig()
        self.textract_client = boto3.client(
            'textract',
            region_name=self.aws_config.region,
            aws_access_key_id=self.aws_config.access_key,
            aws_secret_access_key=self.aws_config.secret_key
        )
        self.s3_client = boto3.client(
            's3',
            region_name=self.aws_config.region,
            aws_access_key_id=self.aws_config.access_key,
            aws_secret_access_key=self.aws_config.secret_key
        )
        self.comprehend_client = boto3.client(
            'comprehend',
            region_name=self.aws_config.region,
            aws_access_key_id=self.aws_config.access_key,
            aws_secret_access_key=self.aws_config.secret_key
        )
        self.file_validator = FileValidator()
        
        # Document type classification patterns
        self.document_patterns = {
            'income_certificate': [
                'salary certificate', 'income certificate', 'employment letter',
                'salary slip', 'pay stub', 'compensation letter'
            ],
            'bank_statement': [
                'bank statement', 'account statement', 'transaction history',
                'monthly statement', 'banking summary'
            ],
            'identity_proof': [
                'aadhar', 'passport', 'driving license', 'voter id',
                'pan card', 'identity card', 'government id'
            ],
            'tax_return': [
                'tax return', 'itr', 'income tax', 'tax filing',
                'form 16', 'tax certificate'
            ],
            'property_document': [
                'property deed', 'sale deed', 'property paper',
                'ownership document', 'title deed'
            ],
            'loan_application': [
                'loan application', 'application form', 'loan request',
                'credit application', 'mortgage application'
            ]
        }

    def is_valid_format(self, filename: str) -> bool:
        """Validate file format"""
        return self.file_validator.is_valid_format(filename)

    def process_document(self, file) -> Dict[str, Any]:
        """Main document processing pipeline"""
        try:
            # Upload to S3
            s3_key = self._upload_to_s3(file)
            
            # Extract text and data using Textract
            extraction_result = self._extract_with_textract(s3_key)
            
            # Classify document type
            classification = self._classify_document(extraction_result['text'])
            
            # Extract structured data based on document type
            structured_data = self._extract_structured_data(
                extraction_result, classification['document_type']
            )
            
            # Calculate confidence scores
            confidence_score = self._calculate_confidence(
                extraction_result, classification, structured_data
            )
            
            return {
                'document_id': s3_key.split('/')[-1].split('.')[0],
                's3_key': s3_key,
                'classification': classification,
                'extracted_data': structured_data,
                'raw_text': extraction_result['text'],
                'textract_response': extraction_result['raw_response'],
                'confidence_score': confidence_score,
                'processing_timestamp': self._get_timestamp()
            }
            
        except Exception as e:
            logger.error("Document processing failed", error=str(e))
            raise

    def _upload_to_s3(self, file) -> str:
        """Upload file to S3 and return key"""
        try:
            file_content = file.read()
            file.seek(0)  # Reset file pointer
            
            # Generate unique key
            timestamp = self._get_timestamp()
            filename = f"{timestamp}_{file.filename}"
            s3_key = f"{os.getenv('S3_RAW_PREFIX', 'raw/')}{filename}"
            
            self.s3_client.put_object(
                Bucket=os.getenv('S3_BUCKET_NAME'),
                Key=s3_key,
                Body=file_content,
                ContentType=file.content_type or 'application/octet-stream'
            )
            
            logger.info("File uploaded to S3", s3_key=s3_key)
            return s3_key
            
        except Exception as e:
            logger.error("S3 upload failed", error=str(e))
            raise

    def _extract_with_textract(self, s3_key: str) -> Dict[str, Any]:
        """Extract text and data using AWS Textract"""
        try:
            # Start document analysis
            response = self.textract_client.analyze_document(
                Document={
                    'S3Object': {
                        'Bucket': os.getenv('S3_BUCKET_NAME'),
                        'Name': s3_key
                    }
                },
                FeatureTypes=['TABLES', 'FORMS', 'SIGNATURES']
            )
            
            # Extract plain text
            text_content = self._extract_text_from_textract(response)
            
            # Extract key-value pairs
            key_value_pairs = self._extract_key_values_from_textract(response)
            
            # Extract tables
            tables = self._extract_tables_from_textract(response)
            
            return {
                'text': text_content,
                'key_value_pairs': key_value_pairs,
                'tables': tables,
                'raw_response': response
            }
            
        except Exception as e:
            logger.error("Textract extraction failed", s3_key=s3_key, error=str(e))
            raise

    def _classify_document(self, text: str) -> Dict[str, Any]:
        """Classify document type using pattern matching and Comprehend"""
        try:
            text_lower = text.lower()
            
            # Pattern-based classification
            classification_scores = {}
            for doc_type, patterns in self.document_patterns.items():
                score = sum(1 for pattern in patterns if pattern in text_lower)
                if score > 0:
                    classification_scores[doc_type] = score / len(patterns)
            
            # Get the highest scoring document type
            if classification_scores:
                best_match = max(classification_scores.items(), key=lambda x: x[1])
                primary_type = best_match[0]
                confidence = best_match[1]
            else:
                primary_type = 'unknown'
                confidence = 0.0
            
            # Use Comprehend for additional entity detection
            entities = self._detect_entities_with_comprehend(text)
            
            return {
                'document_type': primary_type,
                'confidence': confidence,
                'alternative_types': classification_scores,
                'detected_entities': entities
            }
            
        except Exception as e:
            logger.error("Document classification failed", error=str(e))
            return {
                'document_type': 'unknown',
                'confidence': 0.0,
                'alternative_types': {},
                'detected_entities': []
            }

    def _detect_entities_with_comprehend(self, text: str) -> List[Dict]:
        """Detect entities using AWS Comprehend"""
        try:
            # Truncate text if too long for Comprehend
            max_length = 5000
            if len(text) > max_length:
                text = text[:max_length]
            
            response = self.comprehend_client.detect_entities(
                Text=text,
                LanguageCode='en'
            )
            
            return response.get('Entities', [])
            
        except Exception as e:
            logger.error("Comprehend entity detection failed", error=str(e))
            return []

    def _extract_structured_data(self, extraction_result: Dict, doc_type: str) -> Dict[str, Any]:
        """Extract structured data based on document type"""
        structured_data = {}
        
        try:
            if doc_type == 'income_certificate':
                structured_data = self._extract_income_data(extraction_result)
            elif doc_type == 'bank_statement':
                structured_data = self._extract_bank_statement_data(extraction_result)
            elif doc_type == 'identity_proof':
                structured_data = self._extract_identity_data(extraction_result)
            elif doc_type == 'tax_return':
                structured_data = self._extract_tax_data(extraction_result)
            elif doc_type == 'property_document':
                structured_data = self._extract_property_data(extraction_result)
            elif doc_type == 'loan_application':
                structured_data = self._extract_loan_application_data(extraction_result)
            else:
                structured_data = self._extract_generic_data(extraction_result)
                
        except Exception as e:
            logger.error("Structured data extraction failed", doc_type=doc_type, error=str(e))
            structured_data = self._extract_generic_data(extraction_result)
        
        return structured_data

    def _extract_income_data(self, extraction_result: Dict) -> Dict[str, Any]:
        """Extract income certificate specific data"""
        data = {}
        key_values = extraction_result.get('key_value_pairs', {})
        
        # Look for common income certificate fields
        income_fields = [
            'salary', 'basic salary', 'gross salary', 'net salary',
            'monthly income', 'annual income', 'compensation'
        ]
        
        for field in income_fields:
            for key, value in key_values.items():
                if field in key.lower():
                    data[field.replace(' ', '_')] = value
        
        # Extract employee details
        data.update(self._extract_person_details(extraction_result))
        
        return data

    def _extract_bank_statement_data(self, extraction_result: Dict) -> Dict[str, Any]:
        """Extract bank statement specific data"""
        data = {}
        tables = extraction_result.get('tables', [])
        
        # Extract account information
        data.update(self._extract_account_details(extraction_result))
        
        # Extract transactions from tables
        transactions = []
        for table in tables:
            if self._is_transaction_table(table):
                transactions.extend(self._parse_transaction_table(table))
        
        data['transactions'] = transactions
        data['transaction_count'] = len(transactions)
        
        if transactions:
            data['balance_summary'] = self._calculate_balance_summary(transactions)
        
        return data

    def _extract_identity_data(self, extraction_result: Dict) -> Dict[str, Any]:
        """Extract identity document specific data"""
        data = {}
        
        # Extract person details
        data.update(self._extract_person_details(extraction_result))
        
        # Extract document specific fields
        key_values = extraction_result.get('key_value_pairs', {})
        
        identity_fields = [
            'document number', 'id number', 'passport number',
            'aadhar number', 'pan number', 'license number'
        ]
        
        for field in identity_fields:
            for key, value in key_values.items():
                if field in key.lower():
                    data[field.replace(' ', '_')] = value
        
        return data

    def _extract_tax_data(self, extraction_result: Dict) -> Dict[str, Any]:
        """Extract tax return specific data"""
        data = {}
        
        # Extract tax specific fields
        key_values = extraction_result.get('key_value_pairs', {})
        
        tax_fields = [
            'total income', 'taxable income', 'tax paid',
            'assessment year', 'financial year', 'refund amount'
        ]
        
        for field in tax_fields:
            for key, value in key_values.items():
                if field in key.lower():
                    data[field.replace(' ', '_')] = value
        
        data.update(self._extract_person_details(extraction_result))
        
        return data

    def _extract_property_data(self, extraction_result: Dict) -> Dict[str, Any]:
        """Extract property document specific data"""
        data = {}
        
        key_values = extraction_result.get('key_value_pairs', {})
        
        property_fields = [
            'property value', 'sale price', 'property area',
            'survey number', 'registration number', 'stamp duty'
        ]
        
        for field in property_fields:
            for key, value in key_values.items():
                if field in key.lower():
                    data[field.replace(' ', '_')] = value
        
        # Extract address details
        data.update(self._extract_address_details(extraction_result))
        
        return data

    def _extract_loan_application_data(self, extraction_result: Dict) -> Dict[str, Any]:
        """Extract loan application specific data"""
        data = {}
        
        key_values = extraction_result.get('key_value_pairs', {})
        
        loan_fields = [
            'loan amount', 'loan tenure', 'interest rate',
            'monthly income', 'loan purpose', 'collateral'
        ]
        
        for field in loan_fields:
            for key, value in key_values.items():
                if field in key.lower():
                    data[field.replace(' ', '_')] = value
        
        data.update(self._extract_person_details(extraction_result))
        
        return data

    def _extract_generic_data(self, extraction_result: Dict) -> Dict[str, Any]:
        """Extract generic data from any document"""
        data = {
            'key_value_pairs': extraction_result.get('key_value_pairs', {}),
            'tables_count': len(extraction_result.get('tables', [])),
            'text_length': len(extraction_result.get('text', ''))
        }
        
        # Try to extract common fields
        data.update(self._extract_person_details(extraction_result))
        data.update(self._extract_address_details(extraction_result))
        data.update(self._extract_financial_details(extraction_result))
        
        return data

    def _extract_person_details(self, extraction_result: Dict) -> Dict[str, Any]:
        """Extract person-related information"""
        data = {}
        entities = extraction_result.get('classification', {}).get('detected_entities', [])
        
        for entity in entities:
            if entity['Type'] == 'PERSON':
                data['person_name'] = entity['Text']
            elif entity['Type'] == 'DATE':
                if 'birth' in entity['Text'].lower() or 'dob' in entity['Text'].lower():
                    data['date_of_birth'] = entity['Text']
        
        return data

    def _extract_address_details(self, extraction_result: Dict) -> Dict[str, Any]:
        """Extract address information"""
        data = {}
        entities = extraction_result.get('classification', {}).get('detected_entities', [])
        
        for entity in entities:
            if entity['Type'] == 'LOCATION':
                data['address'] = entity['Text']
        
        return data

    def _extract_account_details(self, extraction_result: Dict) -> Dict[str, Any]:
        """Extract bank account details"""
        data = {}
        key_values = extraction_result.get('key_value_pairs', {})
        
        account_fields = [
            'account number', 'account holder', 'bank name',
            'branch', 'ifsc', 'opening balance', 'closing balance'
        ]
        
        for field in account_fields:
            for key, value in key_values.items():
                if field in key.lower():
                    data[field.replace(' ', '_')] = value
        
        return data

    def _extract_financial_details(self, extraction_result: Dict) -> Dict[str, Any]:
        """Extract financial information"""
        data = {}
        text = extraction_result.get('text', '')
        
        # Look for currency amounts using regex
        import re
        currency_pattern = r'[₹$€£¥]\s*[\d,]+\.?\d*'
        amounts = re.findall(currency_pattern, text)
        
        if amounts:
            data['detected_amounts'] = amounts
        
        return data

    def _extract_text_from_textract(self, response: Dict) -> str:
        """Extract plain text from Textract response"""
        text_blocks = []
        
        for block in response.get('Blocks', []):
            if block['BlockType'] == 'LINE':
                text_blocks.append(block.get('Text', ''))
        
        return '\n'.join(text_blocks)

    def _extract_key_values_from_textract(self, response: Dict) -> Dict[str, str]:
        """Extract key-value pairs from Textract response"""
        key_value_pairs = {}
        
        # This is a simplified extraction - in production, you'd want more sophisticated parsing
        for block in response.get('Blocks', []):
            if block['BlockType'] == 'KEY_VALUE_SET':
                # Complex logic to match keys and values would go here
                pass
        
        return key_value_pairs

    def _extract_tables_from_textract(self, response: Dict) -> List[Dict]:
        """Extract tables from Textract response"""
        tables = []
        
        # Extract table structure from Textract response
        # This is a simplified version - production code would be more complex
        for block in response.get('Blocks', []):
            if block['BlockType'] == 'TABLE':
                table_data = {
                    'id': block['Id'],
                    'rows': [],
                    'confidence': block.get('Confidence', 0)
                }
                tables.append(table_data)
        
        return tables

    def _is_transaction_table(self, table: Dict) -> bool:
        """Check if table contains transaction data"""
        # Simple heuristic - look for common transaction headers
        transaction_headers = ['date', 'amount', 'description', 'balance', 'debit', 'credit']
        
        if 'rows' in table and table['rows']:
            first_row = table['rows'][0] if table['rows'] else []
            header_text = ' '.join(first_row).lower()
            
            return any(header in header_text for header in transaction_headers)
        
        return False

    def _parse_transaction_table(self, table: Dict) -> List[Dict]:
        """Parse transaction table data"""
        transactions = []
        
        # Simplified transaction parsing
        for row in table.get('rows', [])[1:]:  # Skip header row
            if len(row) >= 3:  # Minimum columns for a transaction
                transaction = {
                    'date': row[0] if len(row) > 0 else '',
                    'description': row[1] if len(row) > 1 else '',
                    'amount': row[2] if len(row) > 2 else '',
                    'balance': row[3] if len(row) > 3 else ''
                }
                transactions.append(transaction)
        
        return transactions

    def _calculate_balance_summary(self, transactions: List[Dict]) -> Dict[str, Any]:
        """Calculate balance summary from transactions"""
        summary = {
            'total_debits': 0,
            'total_credits': 0,
            'average_balance': 0,
            'transaction_count': len(transactions)
        }
        
        # Simplified calculation - would need more sophisticated parsing in production
        return summary

    def _calculate_confidence(self, extraction_result: Dict, classification: Dict, structured_data: Dict) -> float:
        """Calculate overall confidence score"""
        scores = []
        
        # Textract confidence
        if 'raw_response' in extraction_result:
            textract_confidences = []
            for block in extraction_result['raw_response'].get('Blocks', []):
                if 'Confidence' in block:
                    textract_confidences.append(block['Confidence'])
            
            if textract_confidences:
                scores.append(sum(textract_confidences) / len(textract_confidences) / 100)
        
        # Classification confidence
        scores.append(classification.get('confidence', 0))
        
        # Data extraction completeness
        data_completeness = len(structured_data) / 10.0  # Assume 10 fields is complete
        scores.append(min(data_completeness, 1.0))
        
        return sum(scores) / len(scores) if scores else 0.0

    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()
