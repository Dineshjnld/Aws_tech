"""
Fraud Detection Service
Implements advanced fraud detection and risk scoring for loan documents
"""
import numpy as np
from typing import Dict, Any, List
import structlog
from datetime import datetime, timedelta
import re
import json

logger = structlog.get_logger()

class FraudDetector:
    def __init__(self):
        # Risk scoring weights
        self.risk_weights = {
            'document_quality': 0.2,
            'data_consistency': 0.25,
            'anomaly_detection': 0.3, 
            'pattern_matching': 0.15,
            'external_validation': 0.1
        }
        
        # Fraud patterns database (in production, this would be more comprehensive)
        self.fraud_patterns = {
            'suspicious_amounts': [
                r'99999+',  # Rounded amounts that look fake
                r'00000+',  # All zeros
            ],
            'suspicious_dates': [
                r'01/01/\d{4}',  # Generic dates
                r'31/12/\d{4}',  # End of year dates
            ],
            'suspicious_text': [
                'template',
                'sample',
                'example',
                'test',
                'dummy',
                'lorem ipsum'
            ]
        }
        
        # Historical fraud indicators
        self.fraud_indicators = {
            'high_risk_income_ranges': [(999999, 1000001)],  # Suspiciously round numbers
            'blacklisted_companies': ['fake corp', 'test company'],
            'suspicious_account_patterns': [r'000000000+', r'111111111+'],
        }

    def calculate_risk_score(self, document_data: Dict[str, Any]) -> float:
        """Calculate comprehensive fraud risk score (0-1, higher = more risky)"""
        try:
            risk_scores = {}
            
            # Document quality assessment
            risk_scores['document_quality'] = self._assess_document_quality_risk(document_data)
            
            # Data consistency check
            risk_scores['data_consistency'] = self._check_data_consistency_risk(document_data)
            
            # Anomaly detection
            risk_scores['anomaly_detection'] = self._detect_anomalies_risk(document_data)
            
            # Pattern matching for known fraud indicators
            risk_scores['pattern_matching'] = self._check_fraud_patterns(document_data)
            
            # External validation (placeholder for real API checks)
            risk_scores['external_validation'] = self._external_validation_risk(document_data)
            
            # Calculate weighted risk score
            total_risk = sum(
                risk_scores[component] * self.risk_weights[component] 
                for component in risk_scores
            )
            
            logger.info(
                "Risk score calculated",
                document_id=document_data.get('document_id'),
                total_risk=total_risk,
                components=risk_scores
            )
            
            return min(total_risk, 1.0)  # Cap at 1.0
            
        except Exception as e:
            logger.error("Risk score calculation failed", error=str(e))
            return 0.5  # Return medium risk on error

    def get_risk_level(self, risk_score: float) -> str:
        """Convert risk score to risk level"""
        if risk_score >= 0.8:
            return 'high'
        elif risk_score >= 0.5:
            return 'medium'
        elif risk_score >= 0.2:
            return 'low'
        else:
            return 'very_low'

    def get_detailed_risk_analysis(self, document_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get detailed fraud risk analysis"""
        try:
            risk_score = self.calculate_risk_score(document_data)
            
            analysis = {
                'overall_risk_score': risk_score,
                'risk_level': self.get_risk_level(risk_score),
                'risk_factors': self._identify_risk_factors(document_data),
                'fraud_indicators': self._identify_fraud_indicators(document_data),
                'recommendations': self._generate_risk_recommendations(risk_score, document_data),
                'monitoring_alerts': self._generate_monitoring_alerts(document_data),
                'analysis_timestamp': datetime.now().isoformat()
            }
            
            return analysis
            
        except Exception as e:
            logger.error("Detailed risk analysis failed", error=str(e))
            return {
                'overall_risk_score': 0.5,
                'risk_level': 'medium',
                'error': str(e)
            }

    def _assess_document_quality_risk(self, document_data: Dict[str, Any]) -> float:
        """Assess risk based on document quality"""
        try:
            quality_indicators = []
            
            # Confidence score from OCR
            confidence_score = document_data.get('confidence_score', 0)
            if confidence_score < 0.6:
                quality_indicators.append(0.8)  # High risk for low confidence
            elif confidence_score < 0.8:
                quality_indicators.append(0.4)  # Medium risk
            else:
                quality_indicators.append(0.1)  # Low risk
            
            # Text length and structure
            raw_text = document_data.get('raw_text', '')
            if len(raw_text) < 100:
                quality_indicators.append(0.7)  # Too little text is suspicious
            elif len(raw_text) > 10000:
                quality_indicators.append(0.3)  # Very long could be suspicious
            else:
                quality_indicators.append(0.1)
            
            # Number of extracted fields
            extracted_data = document_data.get('extracted_data', {})
            if len(extracted_data) < 3:
                quality_indicators.append(0.6)  # Too few fields extracted
            else:
                quality_indicators.append(0.1)
            
            return np.mean(quality_indicators)
            
        except Exception as e:
            logger.error("Document quality risk assessment failed", error=str(e))
            return 0.5

    def _check_data_consistency_risk(self, document_data: Dict[str, Any]) -> float:
        """Check data consistency for fraud indicators"""
        try:
            consistency_risks = []
            extracted_data = document_data.get('extracted_data', {})
            
            # Check for internal contradictions
            consistency_risks.append(self._check_internal_contradictions(extracted_data))
            
            # Check for missing critical relationships
            consistency_risks.append(self._check_missing_relationships(extracted_data))
            
            # Check for impossible values
            consistency_risks.append(self._check_impossible_values(extracted_data))
            
            # Check date logic
            consistency_risks.append(self._check_date_logic(extracted_data))
            
            return np.mean(consistency_risks)
            
        except Exception as e:
            logger.error("Data consistency risk check failed", error=str(e))
            return 0.3

    def _detect_anomalies_risk(self, document_data: Dict[str, Any]) -> float:
        """Detect anomalies that indicate potential fraud"""
        try:
            anomaly_scores = []
            extracted_data = document_data.get('extracted_data', {})
            
            # Statistical anomalies in amounts
            anomaly_scores.append(self._check_amount_anomalies(extracted_data))
            
            # Text pattern anomalies
            anomaly_scores.append(self._check_text_pattern_anomalies(document_data))
            
            # Format anomalies
            anomaly_scores.append(self._check_format_anomalies(extracted_data))
            
            # Frequency anomalies
            anomaly_scores.append(self._check_frequency_anomalies(extracted_data))
            
            return np.mean(anomaly_scores)
            
        except Exception as e:
            logger.error("Anomaly detection failed", error=str(e))
            return 0.2

    def _check_fraud_patterns(self, document_data: Dict[str, Any]) -> float:
        """Check against known fraud patterns"""
        try:
            pattern_matches = 0
            total_patterns = 0
            
            raw_text = document_data.get('raw_text', '').lower()
            extracted_data = document_data.get('extracted_data', {})
            
            # Check suspicious text patterns
            for pattern in self.fraud_patterns['suspicious_text']:
                if pattern.lower() in raw_text:
                    pattern_matches += 1
                total_patterns += 1
            
            # Check suspicious amount patterns
            for key, value in extracted_data.items():
                if 'amount' in key.lower() or 'salary' in key.lower():
                    value_str = str(value)
                    for pattern in self.fraud_patterns['suspicious_amounts']:
                        if re.search(pattern, value_str):
                            pattern_matches += 1
                        total_patterns += 1
            
            # Check suspicious date patterns
            for key, value in extracted_data.items():
                if 'date' in key.lower():
                    value_str = str(value)
                    for pattern in self.fraud_patterns['suspicious_dates']:
                        if re.search(pattern, value_str):
                            pattern_matches += 1
                        total_patterns += 1
            
            # Check against blacklisted entities
            pattern_matches += self._check_blacklisted_entities(extracted_data)
            total_patterns += 10  # Assume 10 blacklist checks
            
            if total_patterns == 0:
                return 0.1
            
            match_ratio = pattern_matches / total_patterns
            return min(match_ratio * 2, 1.0)  # Scale up the risk
            
        except Exception as e:
            logger.error("Fraud pattern checking failed", error=str(e))
            return 0.2

    def _external_validation_risk(self, document_data: Dict[str, Any]) -> float:
        """Assess risk based on external validation (placeholder)"""
        try:
            # In production, this would make actual API calls to:
            # - PAN verification
            # - Aadhar verification
            # - Bank account verification
            # - Company registration checks
            # - Credit bureau checks
            
            extracted_data = document_data.get('extracted_data', {})
            validation_failures = 0
            total_validations = 0
            
            # Mock validation checks
            if 'pan_number' in extracted_data:
                # Mock PAN validation
                pan = extracted_data['pan_number']
                if not self._validate_pan_format(pan):
                    validation_failures += 1
                total_validations += 1
            
            if 'account_number' in extracted_data:
                # Mock account validation
                account = extracted_data['account_number']
                if not self._validate_account_format(account):
                    validation_failures += 1
                total_validations += 1
            
            if total_validations == 0:
                return 0.3  # Medium risk if no validations possible
            
            failure_ratio = validation_failures / total_validations
            return failure_ratio
            
        except Exception as e:
            logger.error("External validation risk assessment failed", error=str(e))
            return 0.3

    def _identify_risk_factors(self, document_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify specific risk factors"""
        risk_factors = []
        
        try:
            # Low document quality
            confidence = document_data.get('confidence_score', 0)
            if confidence < 0.7:
                risk_factors.append({
                    'factor': 'low_document_quality',
                    'severity': 'high' if confidence < 0.5 else 'medium',
                    'description': f'Document confidence score is {confidence:.2f}',
                    'impact': 'Document may be tampered or of poor quality'
                })
            
            # Missing critical data
            extracted_data = document_data.get('extracted_data', {})
            if len(extracted_data) < 3:
                risk_factors.append({
                    'factor': 'insufficient_data',
                    'severity': 'high',
                    'description': f'Only {len(extracted_data)} fields extracted',
                    'impact': 'Cannot perform comprehensive validation'
                })
            
            # Check for suspicious patterns
            suspicious_patterns = self._find_suspicious_patterns(document_data)
            risk_factors.extend(suspicious_patterns)
            
        except Exception as e:
            logger.error("Risk factor identification failed", error=str(e))
        
        return risk_factors

    def _identify_fraud_indicators(self, document_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify specific fraud indicators"""
        fraud_indicators = []
        
        try:
            extracted_data = document_data.get('extracted_data', {})
            raw_text = document_data.get('raw_text', '').lower()
            
            # Check for template/sample text
            template_words = ['template', 'sample', 'example', 'test', 'dummy']
            for word in template_words:
                if word in raw_text:
                    fraud_indicators.append({
                        'indicator': 'template_text',
                        'severity': 'high',
                        'description': f'Document contains "{word}" text',
                        'confidence': 0.9
                    })
            
            # Check for suspicious amounts
            for key, value in extracted_data.items():
                if 'amount' in key.lower() or 'salary' in key.lower():
                    if self._is_suspicious_amount(str(value)):
                        fraud_indicators.append({
                            'indicator': 'suspicious_amount',
                            'severity': 'medium',
                            'description': f'Suspicious amount pattern: {value}',
                            'confidence': 0.7
                        })
            
            # Check for impossible dates
            date_issues = self._check_impossible_dates(extracted_data)
            fraud_indicators.extend(date_issues)
            
        except Exception as e:
            logger.error("Fraud indicator identification failed", error=str(e))
        
        return fraud_indicators

    def _generate_risk_recommendations(self, risk_score: float, document_data: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on risk assessment"""
        recommendations = []
        
        if risk_score >= 0.8:
            recommendations.extend([
                "REJECT application - High fraud risk detected",
                "Conduct thorough manual investigation",
                "Request original documents for verification",
                "Consider blacklisting associated entities"
            ])
        elif risk_score >= 0.6:
            recommendations.extend([
                "HOLD application for detailed review",
                "Request additional documentation",
                "Perform enhanced due diligence",
                "Consider in-person verification"
            ])
        elif risk_score >= 0.4:
            recommendations.extend([
                "Proceed with additional verification",
                "Cross-check with external databases",
                "Monitor for any changes in risk profile"
            ])
        else:
            recommendations.extend([
                "Low risk - proceed with standard process",
                "Standard verification procedures apply"
            ])
        
        return recommendations

    def _generate_monitoring_alerts(self, document_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate monitoring alerts for suspicious activities"""
        alerts = []
        
        try:
            extracted_data = document_data.get('extracted_data', {})
            
            # High-value transaction alert
            for key, value in extracted_data.items():
                if 'amount' in key.lower() or 'salary' in key.lower():
                    try:
                        amount = float(str(value).replace(',', '').replace('₹', ''))
                        if amount > 1000000:  # 10 lakh threshold
                            alerts.append({
                                'type': 'high_value',
                                'message': f'High value detected: ₹{amount:,.0f}',
                                'priority': 'high',
                                'action_required': 'Enhanced verification'
                            })
                    except:
                        pass
            
            # Suspicious entity alert
            company_names = [v for k, v in extracted_data.items() if 'company' in k.lower()]
            for company in company_names:
                if company.lower() in self.fraud_indicators['blacklisted_companies']:
                    alerts.append({
                        'type': 'blacklisted_entity',
                        'message': f'Blacklisted company detected: {company}',
                        'priority': 'critical',
                        'action_required': 'Immediate review'
                    })
            
        except Exception as e:
            logger.error("Monitoring alert generation failed", error=str(e))
        
        return alerts

    # Helper methods for fraud detection
    def _check_internal_contradictions(self, extracted_data: Dict[str, Any]) -> float:
        """Check for internal contradictions in data"""
        contradictions = 0
        total_checks = 0
        
        # Example: Check if salary and tax don't match
        # This would be more sophisticated in production
        
        return contradictions / max(total_checks, 1)

    def _check_missing_relationships(self, extracted_data: Dict[str, Any]) -> float:
        """Check for missing logical relationships"""
        missing_relationships = 0
        total_relationships = 0
        
        # Example: If there's a salary, there should be a company name
        if any('salary' in k.lower() for k in extracted_data.keys()):
            total_relationships += 1
            if not any('company' in k.lower() for k in extracted_data.keys()):
                missing_relationships += 1
        
        return missing_relationships / max(total_relationships, 1)

    def _check_impossible_values(self, extracted_data: Dict[str, Any]) -> float:
        """Check for logically impossible values"""
        impossible_values = 0
        total_values = 0
        
        for key, value in extracted_data.items():
            total_values += 1
            
            # Check for negative salaries
            if 'salary' in key.lower():
                try:
                    amount = float(str(value).replace(',', '').replace('₹', ''))
                    if amount < 0:
                        impossible_values += 1
                except:
                    pass
        
        return impossible_values / max(total_values, 1)

    def _check_date_logic(self, extracted_data: Dict[str, Any]) -> float:
        """Check for illogical dates"""
        date_issues = 0
        total_dates = 0
        
        # Check for future dates where they shouldn't be
        # Check for dates that are too old
        # This would be more sophisticated in production
        
        return date_issues / max(total_dates, 1)

    def _check_amount_anomalies(self, extracted_data: Dict[str, Any]) -> float:
        """Check for anomalous amounts"""
        anomaly_score = 0.0
        
        amounts = []
        for key, value in extracted_data.items():
            if 'amount' in key.lower() or 'salary' in key.lower():
                try:
                    amount = float(str(value).replace(',', '').replace('₹', ''))
                    amounts.append(amount)
                except:
                    pass
        
        if amounts:
            # Check for suspiciously round numbers
            round_numbers = sum(1 for amt in amounts if amt % 10000 == 0)
            if round_numbers / len(amounts) > 0.5:
                anomaly_score += 0.3
            
            # Check for amounts with all same digits
            same_digit_amounts = sum(1 for amt in amounts if len(set(str(int(amt)))) == 1)
            if same_digit_amounts > 0:
                anomaly_score += 0.5
        
        return min(anomaly_score, 1.0)

    def _check_text_pattern_anomalies(self, document_data: Dict[str, Any]) -> float:
        """Check for text pattern anomalies"""
        raw_text = document_data.get('raw_text', '')
        
        # Check for repeated patterns
        words = raw_text.lower().split()
        if len(words) > 0:
            unique_words = len(set(words))
            repetition_ratio = 1 - (unique_words / len(words))
            
            if repetition_ratio > 0.7:  # High repetition is suspicious
                return 0.6
        
        return 0.1

    def _check_format_anomalies(self, extracted_data: Dict[str, Any]) -> float:
        """Check for format anomalies"""
        format_issues = 0
        total_fields = len(extracted_data)
        
        for key, value in extracted_data.items():
            # Check for unusual formatting
            if isinstance(value, str):
                # Check for mixed scripts (English + other languages)
                if any(ord(char) > 127 for char in value):
                    format_issues += 0.5
                
                # Check for unusual special characters
                special_chars = sum(1 for char in value if not char.isalnum() and char not in ' .,-()')
                if special_chars > len(value) * 0.3:
                    format_issues += 0.3
        
        return format_issues / max(total_fields, 1)

    def _check_frequency_anomalies(self, extracted_data: Dict[str, Any]) -> float:
        """Check for frequency-based anomalies"""
        # This would typically check against historical patterns
        # For now, return a baseline
        return 0.1

    def _check_blacklisted_entities(self, extracted_data: Dict[str, Any]) -> int:
        """Check against blacklisted entities"""
        matches = 0
        
        for key, value in extracted_data.items():
            if 'company' in key.lower():
                if str(value).lower() in self.fraud_indicators['blacklisted_companies']:
                    matches += 1
        
        return matches

    def _validate_pan_format(self, pan: str) -> bool:
        """Validate PAN number format"""
        pan_pattern = r'^[A-Z]{5}[0-9]{4}[A-Z]{1}$'
        return bool(re.match(pan_pattern, pan.upper()))

    def _validate_account_format(self, account: str) -> bool:
        """Validate bank account number format"""
        # Basic validation - account should be numeric and reasonable length
        return account.isdigit() and 9 <= len(account) <= 18

    def _find_suspicious_patterns(self, document_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Find suspicious patterns in document"""
        patterns = []
        
        raw_text = document_data.get('raw_text', '').lower()
        
        # Check for watermarks or security text
        security_terms = ['confidential', 'watermark', 'copy', 'duplicate']
        for term in security_terms:
            if term in raw_text:
                patterns.append({
                    'factor': 'security_text',
                    'severity': 'medium',
                    'description': f'Document contains "{term}" text',
                    'impact': 'May indicate copied or unofficial document'
                })
        
        return patterns

    def _is_suspicious_amount(self, amount_str: str) -> bool:
        """Check if an amount is suspicious"""
        try:
            # Remove currency symbols and commas
            clean_amount = amount_str.replace(',', '').replace('₹', '').replace('$', '')
            
            # Check for patterns that suggest fraud
            if clean_amount == '0' * len(clean_amount):  # All zeros
                return True
            
            if clean_amount == '9' * len(clean_amount):  # All nines
                return True
            
            # Check for suspiciously round numbers
            amount = float(clean_amount)
            if amount > 10000 and amount % 10000 == 0:  # Very round amounts
                return True
            
        except:
            return True  # If can't parse, consider suspicious
        
        return False

    def _check_impossible_dates(self, extracted_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check for impossible or suspicious dates"""
        date_issues = []
        
        for key, value in extracted_data.items():
            if 'date' in key.lower():
                # Check for obviously fake dates
                if '01/01/' in str(value) or '31/12/' in str(value):
                    date_issues.append({
                        'indicator': 'suspicious_date',
                        'severity': 'medium',
                        'description': f'Generic date pattern: {value}',
                        'confidence': 0.6
                    })
        
        return date_issues
