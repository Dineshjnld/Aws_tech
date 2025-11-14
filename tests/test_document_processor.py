"""
Unit Tests for Document Processor
"""
import unittest
from unittest.mock import Mock, patch, MagicMock
import pytest
from src.services.document_processor import DocumentProcessor

class TestDocumentProcessor(unittest.TestCase):
    def setUp(self):
        self.processor = DocumentProcessor()
    
    def test_is_valid_format_pdf(self):
        """Test PDF format validation"""
        self.assertTrue(self.processor.is_valid_format('document.pdf'))
        self.assertTrue(self.processor.is_valid_format('DOCUMENT.PDF'))
    
    def test_is_valid_format_image(self):
        """Test image format validation"""
        self.assertTrue(self.processor.is_valid_format('image.jpg'))
        self.assertTrue(self.processor.is_valid_format('image.jpeg'))
        self.assertTrue(self.processor.is_valid_format('image.png'))
        self.assertTrue(self.processor.is_valid_format('image.tiff'))
    
    def test_is_invalid_format(self):
        """Test invalid format rejection"""
        self.assertFalse(self.processor.is_valid_format('document.txt'))
        self.assertFalse(self.processor.is_valid_format('document.docx'))
        self.assertFalse(self.processor.is_valid_format(''))
    
    def test_classify_income_document(self):
        """Test income certificate classification"""
        text = "salary certificate employment letter monthly income"
        classification = self.processor._classify_document(text)
        
        self.assertEqual(classification['document_type'], 'income_certificate')
        self.assertGreater(classification['confidence'], 0)
    
    def test_classify_bank_statement(self):
        """Test bank statement classification"""
        text = "bank statement account statement transaction history"
        classification = self.processor._classify_document(text)
        
        self.assertEqual(classification['document_type'], 'bank_statement')
        self.assertGreater(classification['confidence'], 0)
    
    def test_extract_income_data(self):
        """Test income data extraction"""
        extraction_result = {
            'key_value_pairs': {
                'salary': '50000',
                'basic salary': '40000',
                'employee name': 'John Doe'
            },
            'classification': {
                'detected_entities': [
                    {'Type': 'PERSON', 'Text': 'John Doe'}
                ]
            }
        }
        
        structured_data = self.processor._extract_income_data(extraction_result)
        
        self.assertIn('salary', structured_data)
        self.assertIn('person_name', structured_data)
    
    @patch('boto3.client')
    def test_textract_integration(self, mock_boto_client):
        """Test Textract integration"""
        mock_textract = Mock()
        mock_boto_client.return_value = mock_textract
        
        mock_textract.analyze_document.return_value = {
            'Blocks': [
                {
                    'BlockType': 'LINE',
                    'Text': 'Sample text',
                    'Confidence': 95.0
                }
            ]
        }
        
        result = self.processor._extract_with_textract('test-key')
        
        self.assertIn('text', result)
        self.assertIn('key_value_pairs', result)
        self.assertIn('tables', result)

if __name__ == '__main__':
    unittest.main()
