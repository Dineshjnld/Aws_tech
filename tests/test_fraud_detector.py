"""
Unit Tests for Fraud Detector
"""
import unittest
from src.services.fraud_detector import FraudDetector

class TestFraudDetector(unittest.TestCase):
    def setUp(self):
        self.fraud_detector = FraudDetector()
    
    def test_calculate_risk_score_low_risk(self):
        """Test low risk document scoring"""
        document_data = {
            'document_id': 'test_001',
            'confidence_score': 0.95,
            'extracted_data': {
                'salary': '50000',
                'company_name': 'TechCorp',
                'employee_name': 'John Doe'
            },
            'raw_text': 'This is a legitimate salary certificate for John Doe working at TechCorp.'
        }
        
        risk_score = self.fraud_detector.calculate_risk_score(document_data)
        
        self.assertIsInstance(risk_score, float)
        self.assertGreaterEqual(risk_score, 0.0)
        self.assertLessEqual(risk_score, 1.0)
        self.assertLess(risk_score, 0.5)  # Should be low risk
    
    def test_calculate_risk_score_high_risk(self):
        """Test high risk document scoring"""
        document_data = {
            'document_id': 'test_002',
            'confidence_score': 0.3,  # Very low confidence
            'extracted_data': {
                'salary': '999999',  # Suspicious round number
                'company_name': 'test company'  # Blacklisted
            },
            'raw_text': 'This is a sample template document for testing purposes.'
        }
        
        risk_score = self.fraud_detector.calculate_risk_score(document_data)
        
        self.assertGreater(risk_score, 0.5)  # Should be high risk
    
    def test_get_risk_level(self):
        """Test risk level categorization"""
        self.assertEqual(self.fraud_detector.get_risk_level(0.9), 'high')
        self.assertEqual(self.fraud_detector.get_risk_level(0.6), 'medium')
        self.assertEqual(self.fraud_detector.get_risk_level(0.3), 'low')
        self.assertEqual(self.fraud_detector.get_risk_level(0.1), 'very_low')
    
    def test_suspicious_amount_detection(self):
        """Test suspicious amount detection"""
        self.assertTrue(self.fraud_detector._is_suspicious_amount('999999'))
        self.assertTrue(self.fraud_detector._is_suspicious_amount('000000'))
        self.assertTrue(self.fraud_detector._is_suspicious_amount('100000'))  # Very round
        self.assertFalse(self.fraud_detector._is_suspicious_amount('45750'))  # Normal
    
    def test_fraud_pattern_detection(self):
        """Test fraud pattern detection"""
        document_data = {
            'raw_text': 'This is a sample template document',
            'extracted_data': {
                'amount': '999999',
                'date': '01/01/2024'
            }
        }
        
        pattern_score = self.fraud_detector._check_fraud_patterns(document_data)
        
        self.assertGreater(pattern_score, 0)  # Should detect patterns

if __name__ == '__main__':
    unittest.main()
