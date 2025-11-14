"""
AI Analyzer Service
Uses Amazon Bedrock and other AI services for document analysis, summarization, and decision support
"""
import boto3
import json
from typing import Dict, Any, List
import structlog
from datetime import datetime

from ..utils.aws_config import AWSConfig

logger = structlog.get_logger()

class AIAnalyzer:
    def __init__(self):
        self.aws_config = AWSConfig()
        self.bedrock_client = boto3.client(
            'bedrock-runtime',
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
        
        self.model_id = "anthropic.claude-v2"  # Can be configured

    def analyze_document(self, document_data: Dict[str, Any]) -> Dict[str, Any]:
        """Comprehensive AI analysis of a document"""
        try:
            analysis_result = {
                'document_id': document_data.get('document_id'),
                'analysis_timestamp': datetime.now().isoformat(),
                'summary': None,
                'key_insights': [],
                'risk_indicators': [],
                'data_quality_score': 0.0,
                'completeness_check': {},
                'anomaly_flags': [],
                'recommendations': []
            }
            
            # Generate document summary
            analysis_result['summary'] = self._generate_summary(document_data)
            
            # Extract key insights
            analysis_result['key_insights'] = self._extract_key_insights(document_data)
            
            # Identify risk indicators
            analysis_result['risk_indicators'] = self._identify_risk_indicators(document_data)
            
            # Assess data quality
            analysis_result['data_quality_score'] = self._assess_data_quality(document_data)
            
            # Check document completeness
            analysis_result['completeness_check'] = self._check_completeness(document_data)
            
            # Detect anomalies
            analysis_result['anomaly_flags'] = self._detect_anomalies(document_data)
            
            # Generate recommendations
            analysis_result['recommendations'] = self._generate_recommendations(document_data, analysis_result)
            
            return analysis_result
            
        except Exception as e:
            logger.error("AI analysis failed", document_id=document_data.get('document_id'), error=str(e))
            raise

    def _generate_summary(self, document_data: Dict[str, Any]) -> str:
        """Generate AI-powered document summary"""
        try:
            doc_type = document_data.get('classification', {}).get('document_type', 'unknown')
            extracted_data = document_data.get('extracted_data', {})
            raw_text = document_data.get('raw_text', '')[:3000]  # Limit text length
            
            prompt = f"""
            Please provide a concise summary of this {doc_type} document for a loan officer.
            
            Document Type: {doc_type}
            
            Key Data Extracted:
            {json.dumps(extracted_data, indent=2)}
            
            Document Text (excerpt):
            {raw_text}
            
            Focus on:
            1. Document authenticity indicators
            2. Key financial information
            3. Compliance with loan requirements
            4. Any red flags or concerns
            
            Provide a professional summary in 2-3 sentences.
            """
            
            response = self._call_bedrock(prompt)
            return response.get('summary', 'Summary generation failed')
            
        except Exception as e:
            logger.error("Summary generation failed", error=str(e))
            return f"Error generating summary: {str(e)}"

    def _extract_key_insights(self, document_data: Dict[str, Any]) -> List[str]:
        """Extract key insights using AI"""
        try:
            insights = []
            
            doc_type = document_data.get('classification', {}).get('document_type')
            extracted_data = document_data.get('extracted_data', {})
            
            if doc_type == 'income_certificate':
                insights.extend(self._analyze_income_insights(extracted_data))
            elif doc_type == 'bank_statement':
                insights.extend(self._analyze_bank_statement_insights(extracted_data))
            elif doc_type == 'identity_proof':
                insights.extend(self._analyze_identity_insights(extracted_data))
            elif doc_type == 'tax_return':
                insights.extend(self._analyze_tax_insights(extracted_data))
            
            # General insights
            insights.extend(self._analyze_general_insights(document_data))
            
            return insights[:10]  # Limit to top 10 insights
            
        except Exception as e:
            logger.error("Key insights extraction failed", error=str(e))
            return ["Error extracting insights"]

    def _identify_risk_indicators(self, document_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify potential risk indicators"""
        try:
            risk_indicators = []
            
            extracted_data = document_data.get('extracted_data', {})
            confidence_score = document_data.get('confidence_score', 0)
            
            # Low confidence score
            if confidence_score < 0.7:
                risk_indicators.append({
                    'type': 'data_quality',
                    'severity': 'medium',
                    'description': f'Low document confidence score: {confidence_score:.2f}',
                    'recommendation': 'Manual review recommended'
                })
            
            # Check for missing critical data
            missing_fields = self._check_missing_critical_fields(document_data)
            if missing_fields:
                risk_indicators.append({
                    'type': 'incomplete_data',
                    'severity': 'high',
                    'description': f'Missing critical fields: {", ".join(missing_fields)}',
                    'recommendation': 'Request additional documentation'
                })
            
            # Document-specific risk checks
            doc_type = document_data.get('classification', {}).get('document_type')
            if doc_type == 'bank_statement':
                risk_indicators.extend(self._check_bank_statement_risks(extracted_data))
            elif doc_type == 'income_certificate':
                risk_indicators.extend(self._check_income_risks(extracted_data))
            
            return risk_indicators
            
        except Exception as e:
            logger.error("Risk indicator identification failed", error=str(e))
            return []

    def _assess_data_quality(self, document_data: Dict[str, Any]) -> float:
        """Assess overall data quality score"""
        try:
            quality_factors = []
            
            # Textract confidence
            confidence_score = document_data.get('confidence_score', 0)
            quality_factors.append(confidence_score)
            
            # Data completeness
            extracted_data = document_data.get('extracted_data', {})
            completeness = len(extracted_data) / 15  # Assume 15 fields is complete
            quality_factors.append(min(completeness, 1.0))
            
            # Text clarity (based on text length and structure)
            raw_text = document_data.get('raw_text', '')
            text_quality = min(len(raw_text) / 1000, 1.0)  # Normalize by expected length
            quality_factors.append(text_quality)
            
            # Classification confidence
            classification_confidence = document_data.get('classification', {}).get('confidence', 0)
            quality_factors.append(classification_confidence)
            
            return sum(quality_factors) / len(quality_factors)
            
        except Exception as e:
            logger.error("Data quality assessment failed", error=str(e))
            return 0.0

    def _check_completeness(self, document_data: Dict[str, Any]) -> Dict[str, Any]:
        """Check document completeness based on type"""
        try:
            doc_type = document_data.get('classification', {}).get('document_type')
            extracted_data = document_data.get('extracted_data', {})
            
            required_fields = self._get_required_fields_by_type(doc_type)
            
            completeness_check = {
                'document_type': doc_type,
                'required_fields': required_fields,
                'present_fields': list(extracted_data.keys()),
                'missing_fields': [],
                'completeness_score': 0.0
            }
            
            present_count = 0
            for field in required_fields:
                if any(field.lower() in key.lower() for key in extracted_data.keys()):
                    present_count += 1
                else:
                    completeness_check['missing_fields'].append(field)
            
            completeness_check['completeness_score'] = present_count / len(required_fields) if required_fields else 1.0
            
            return completeness_check
            
        except Exception as e:
            logger.error("Completeness check failed", error=str(e))
            return {}

    def _detect_anomalies(self, document_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Detect anomalies in the document"""
        try:
            anomalies = []
            extracted_data = document_data.get('extracted_data', {})
            
            # Check for inconsistent dates
            dates = [v for k, v in extracted_data.items() if 'date' in k.lower()]
            if len(dates) > 1:
                anomalies.extend(self._check_date_consistency(dates))
            
            # Check for unrealistic values
            amounts = [v for k, v in extracted_data.items() if 'amount' in k.lower() or 'salary' in k.lower()]
            if amounts:
                anomalies.extend(self._check_amount_reasonableness(amounts))
            
            # Check for formatting inconsistencies
            anomalies.extend(self._check_formatting_consistency(extracted_data))
            
            return anomalies
            
        except Exception as e:
            logger.error("Anomaly detection failed", error=str(e))
            return []

    def _generate_recommendations(self, document_data: Dict[str, Any], analysis_result: Dict[str, Any]) -> List[str]:
        """Generate AI-powered recommendations for loan officers"""
        try:
            recommendations = []
            
            # Based on data quality
            if analysis_result['data_quality_score'] < 0.7:
                recommendations.append("Consider requesting clearer document scans or originals")
            
            # Based on completeness
            missing_fields = analysis_result.get('completeness_check', {}).get('missing_fields', [])
            if missing_fields:
                recommendations.append(f"Request additional information for: {', '.join(missing_fields)}")
            
            # Based on risk indicators
            high_risk_count = sum(1 for risk in analysis_result.get('risk_indicators', []) 
                                if risk.get('severity') == 'high')
            if high_risk_count > 0:
                recommendations.append("Schedule manual review due to high-risk indicators")
            
            # Based on anomalies
            if analysis_result.get('anomaly_flags'):
                recommendations.append("Investigate flagged anomalies before approval")
            
            # Document-specific recommendations
            doc_type = document_data.get('classification', {}).get('document_type')
            recommendations.extend(self._get_document_specific_recommendations(doc_type, document_data))
            
            return recommendations[:5]  # Limit to top 5 recommendations
            
        except Exception as e:
            logger.error("Recommendation generation failed", error=str(e))
            return ["Manual review recommended due to analysis error"]

    def semantic_search(self, query: str) -> List[Dict[str, Any]]:
        """Perform semantic search on documents"""
        try:
            # In a real implementation, this would search a vector database
            # For now, return a mock response
            search_results = [
                {
                    'document_id': 'doc_001',
                    'document_type': 'income_certificate',
                    'relevance_score': 0.95,
                    'summary': 'Income certificate matching search criteria',
                    'key_data': {'salary': '50000', 'company': 'TechCorp'}
                }
            ]
            
            return search_results
            
        except Exception as e:
            logger.error("Semantic search failed", query=query, error=str(e))
            return []

    def validate_loan_application(self, documents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Validate complete loan application using AI"""
        try:
            validation_result = {
                'application_complete': False,
                'confidence_score': 0.0,
                'missing_documents': [],
                'inconsistencies': [],
                'recommendation': 'pending',
                'risk_assessment': 'low'
            }
            
            # Check required document types
            required_docs = ['identity_proof', 'income_certificate', 'bank_statement']
            present_doc_types = [doc.get('classification', {}).get('document_type') for doc in documents]
            
            missing_docs = [doc_type for doc_type in required_docs if doc_type not in present_doc_types]
            validation_result['missing_documents'] = missing_docs
            
            # Check data consistency across documents
            validation_result['inconsistencies'] = self._check_cross_document_consistency(documents)
            
            # Overall assessment
            if not missing_docs and not validation_result['inconsistencies']:
                validation_result['application_complete'] = True
                validation_result['recommendation'] = 'approve'
                validation_result['confidence_score'] = 0.9
            elif missing_docs:
                validation_result['recommendation'] = 'request_documents'
                validation_result['confidence_score'] = 0.3
            else:
                validation_result['recommendation'] = 'manual_review'
                validation_result['confidence_score'] = 0.6
            
            return validation_result
            
        except Exception as e:
            logger.error("Loan application validation failed", error=str(e))
            return {'error': str(e)}

    def _call_bedrock(self, prompt: str) -> Dict[str, Any]:
        """Call Amazon Bedrock for AI processing"""
        try:
            body = {
                "prompt": f"\n\nHuman: {prompt}\n\nAssistant:",
                "max_tokens_to_sample": 1000,
                "temperature": 0.1,
                "top_p": 0.9,
            }
            
            response = self.bedrock_client.invoke_model(
                body=json.dumps(body),
                modelId=self.model_id,
                accept="application/json",
                contentType="application/json"
            )
            
            response_body = json.loads(response.get('body').read())
            
            return {
                'summary': response_body.get('completion', '').strip(),
                'usage': response_body.get('usage', {})
            }
            
        except Exception as e:
            logger.error("Bedrock API call failed", error=str(e))
            return {'summary': f'AI processing failed: {str(e)}'}

    # Helper methods for specific document analysis
    def _analyze_income_insights(self, data: Dict[str, Any]) -> List[str]:
        """Analyze income certificate insights"""
        insights = []
        
        if 'salary' in data:
            try:
                salary = float(data['salary'].replace(',', '').replace('₹', ''))
                if salary > 100000:
                    insights.append(f"High income level: ₹{salary:,.0f}")
                elif salary < 20000:
                    insights.append(f"Low income level: ₹{salary:,.0f}")
            except:
                insights.append("Salary amount needs verification")
        
        return insights

    def _analyze_bank_statement_insights(self, data: Dict[str, Any]) -> List[str]:
        """Analyze bank statement insights"""
        insights = []
        
        if 'transaction_count' in data:
            count = data['transaction_count']
            if count > 100:
                insights.append(f"High transaction activity: {count} transactions")
            elif count < 10:
                insights.append(f"Low transaction activity: {count} transactions")
        
        return insights

    def _analyze_identity_insights(self, data: Dict[str, Any]) -> List[str]:
        """Analyze identity document insights"""
        insights = []
        
        if 'person_name' in data:
            insights.append(f"Document holder: {data['person_name']}")
        
        return insights

    def _analyze_tax_insights(self, data: Dict[str, Any]) -> List[str]:
        """Analyze tax return insights"""
        insights = []
        
        if 'total_income' in data:
            insights.append(f"Declared income: {data['total_income']}")
        
        return insights

    def _analyze_general_insights(self, document_data: Dict[str, Any]) -> List[str]:
        """Analyze general document insights"""
        insights = []
        
        confidence = document_data.get('confidence_score', 0)
        if confidence > 0.9:
            insights.append("High document quality and readability")
        elif confidence < 0.5:
            insights.append("Document quality concerns detected")
        
        return insights

    def _check_missing_critical_fields(self, document_data: Dict[str, Any]) -> List[str]:
        """Check for missing critical fields"""
        doc_type = document_data.get('classification', {}).get('document_type')
        extracted_data = document_data.get('extracted_data', {})
        
        critical_fields = {
            'income_certificate': ['salary', 'person_name'],
            'bank_statement': ['account_number', 'account_holder'],
            'identity_proof': ['person_name', 'document_number'],
            'tax_return': ['total_income', 'assessment_year']
        }
        
        required = critical_fields.get(doc_type, [])
        missing = []
        
        for field in required:
            if not any(field.lower() in key.lower() for key in extracted_data.keys()):
                missing.append(field)
        
        return missing

    def _check_bank_statement_risks(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check bank statement specific risks"""
        risks = []
        
        if 'transaction_count' in data and data['transaction_count'] < 5:
            risks.append({
                'type': 'insufficient_data',
                'severity': 'medium',
                'description': 'Very few transactions in statement',
                'recommendation': 'Request longer statement period'
            })
        
        return risks

    def _check_income_risks(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check income certificate specific risks"""
        risks = []
        
        # Add income-specific risk checks here
        return risks

    def _get_required_fields_by_type(self, doc_type: str) -> List[str]:
        """Get required fields by document type"""
        field_requirements = {
            'income_certificate': ['person_name', 'salary', 'company_name', 'designation'],
            'bank_statement': ['account_number', 'account_holder', 'bank_name', 'statement_period'],
            'identity_proof': ['person_name', 'document_number', 'issue_date'],
            'tax_return': ['person_name', 'total_income', 'tax_paid', 'assessment_year'],
            'property_document': ['property_value', 'owner_name', 'survey_number'],
            'loan_application': ['applicant_name', 'loan_amount', 'loan_purpose']
        }
        
        return field_requirements.get(doc_type, [])

    def _check_date_consistency(self, dates: List[str]) -> List[Dict[str, Any]]:
        """Check consistency of dates in document"""
        anomalies = []
        
        # Simplified date consistency check
        # In production, would parse dates and check for logical consistency
        
        return anomalies

    def _check_amount_reasonableness(self, amounts: List[str]) -> List[Dict[str, Any]]:
        """Check if amounts are reasonable"""
        anomalies = []
        
        # Simplified amount reasonableness check
        # In production, would check against industry standards and patterns
        
        return anomalies

    def _check_formatting_consistency(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check formatting consistency in extracted data"""
        anomalies = []
        
        # Check for consistent formatting patterns
        # This would be more sophisticated in production
        
        return anomalies

    def _get_document_specific_recommendations(self, doc_type: str, document_data: Dict[str, Any]) -> List[str]:
        """Get document type specific recommendations"""
        recommendations = []
        
        if doc_type == 'bank_statement':
            recommendations.append("Verify account balance consistency")
        elif doc_type == 'income_certificate':
            recommendations.append("Cross-verify salary with tax returns")
        
        return recommendations

    def _check_cross_document_consistency(self, documents: List[Dict[str, Any]]) -> List[str]:
        """Check consistency across multiple documents"""
        inconsistencies = []
        
        # Extract names from all documents
        names = []
        for doc in documents:
            data = doc.get('extracted_data', {})
            for key, value in data.items():
                if 'name' in key.lower() and value:
                    names.append(value.lower().strip())
        
        # Check if names are consistent (simple check)
        if len(set(names)) > 1:
            inconsistencies.append("Name inconsistencies across documents")
        
        return inconsistencies
