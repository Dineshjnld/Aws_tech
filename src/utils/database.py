"""
Database Manager
Handles all database operations for document storage and retrieval
"""
import os
from typing import Dict, Any, List, Optional
from datetime import datetime
import json
import structlog
from pymongo import MongoClient
from bson import ObjectId
import redis

logger = structlog.get_logger()

class DatabaseManager:
    def __init__(self):
        # MongoDB connection
        self.mongodb_uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
        self.database_name = os.getenv('DATABASE_NAME', 'bfs_loan_processing')
        
        try:
            self.mongo_client = MongoClient(self.mongodb_uri)
            self.db = self.mongo_client[self.database_name]
            
            # Collections
            self.documents_collection = self.db.documents
            self.applications_collection = self.db.applications
            self.analysis_collection = self.db.analysis
            self.fraud_reports_collection = self.db.fraud_reports
            self.processing_stats_collection = self.db.processing_stats
            
            logger.info("Connected to MongoDB", database=self.database_name)
            
        except Exception as e:
            logger.error("Failed to connect to MongoDB", error=str(e))
            raise
        
        # Redis connection for caching
        try:
            self.redis_client = redis.Redis(
                host=os.getenv('REDIS_HOST', 'localhost'),
                port=int(os.getenv('REDIS_PORT', 6379)),
                db=int(os.getenv('REDIS_DB', 0)),
                decode_responses=True
            )
            self.redis_client.ping()
            logger.info("Connected to Redis")
            
        except Exception as e:
            logger.warning("Failed to connect to Redis, caching disabled", error=str(e))
            self.redis_client = None

    def store_document_result(self, document_result: Dict[str, Any]) -> str:
        """Store document processing result"""
        try:
            # Add metadata
            document_result.update({
                'created_at': datetime.now(),
                'updated_at': datetime.now(),
                'status': 'processed',
                'version': 1
            })
            
            # Insert into MongoDB
            result = self.documents_collection.insert_one(document_result)
            document_id = str(result.inserted_id)
            
            # Cache basic info in Redis
            if self.redis_client:
                cache_key = f"document:{document_id}"
                self.redis_client.setex(
                    cache_key, 
                    3600,  # 1 hour TTL
                    json.dumps({
                        'document_id': document_id,
                        'classification': document_result.get('classification'),
                        'confidence_score': document_result.get('confidence_score'),
                        'status': 'processed'
                    })
                )
            
            # Update processing stats
            self._update_processing_stats('document_processed')
            
            logger.info("Document result stored", document_id=document_id)
            return document_id
            
        except Exception as e:
            logger.error("Failed to store document result", error=str(e))
            raise

    def get_document(self, document_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve document by ID"""
        try:
            # Try cache first
            if self.redis_client:
                cache_key = f"document:{document_id}"
                cached_data = self.redis_client.get(cache_key)
                if cached_data:
                    return json.loads(cached_data)
            
            # Query MongoDB
            document = self.documents_collection.find_one({"_id": ObjectId(document_id)})
            
            if document:
                # Convert ObjectId to string
                document['_id'] = str(document['_id'])
                
                # Cache the result
                if self.redis_client:
                    self.redis_client.setex(cache_key, 3600, json.dumps(document, default=str))
                
                return document
            
            return None
            
        except Exception as e:
            logger.error("Failed to retrieve document", document_id=document_id, error=str(e))
            return None

    def update_analysis(self, document_id: str, analysis_result: Dict[str, Any], fraud_score: float):
        """Update document with analysis results"""
        try:
            # Update document
            update_data = {
                'analysis_result': analysis_result,
                'fraud_score': fraud_score,
                'analyzed_at': datetime.now(),
                'updated_at': datetime.now()
            }
            
            self.documents_collection.update_one(
                {"_id": ObjectId(document_id)},
                {"$set": update_data}
            )
            
            # Store detailed analysis separately
            analysis_record = {
                'document_id': document_id,
                'analysis_result': analysis_result,
                'fraud_score': fraud_score,
                'created_at': datetime.now()
            }
            
            self.analysis_collection.insert_one(analysis_record)
            
            # Clear cache
            if self.redis_client:
                cache_key = f"document:{document_id}"
                self.redis_client.delete(cache_key)
            
            # Update stats
            self._update_processing_stats('document_analyzed')
            
            logger.info("Document analysis updated", document_id=document_id)
            
        except Exception as e:
            logger.error("Failed to update analysis", document_id=document_id, error=str(e))
            raise

    def get_application_documents(self, application_id: str) -> List[Dict[str, Any]]:
        """Get all documents for a loan application"""
        try:
            documents = list(self.documents_collection.find(
                {"application_id": application_id}
            ))
            
            # Convert ObjectIds to strings
            for doc in documents:
                doc['_id'] = str(doc['_id'])
            
            return documents
            
        except Exception as e:
            logger.error("Failed to get application documents", 
                        application_id=application_id, error=str(e))
            return []

    def get_processing_stats(self) -> Dict[str, Any]:
        """Get processing statistics for dashboard"""
        try:
            # Get basic counts
            total_documents = self.documents_collection.count_documents({})
            processed_today = self.documents_collection.count_documents({
                "created_at": {"$gte": datetime.now().replace(hour=0, minute=0, second=0)}
            })
            
            # Get documents by type
            pipeline = [
                {"$group": {
                    "_id": "$classification.document_type",
                    "count": {"$sum": 1}
                }}
            ]
            doc_types = list(self.documents_collection.aggregate(pipeline))
            
            # Get risk distribution
            risk_pipeline = [
                {"$group": {
                    "_id": {
                        "$cond": [
                            {"$gte": ["$fraud_score", 0.8]}, "high",
                            {"$cond": [
                                {"$gte": ["$fraud_score", 0.5]}, "medium", "low"
                            ]}
                        ]
                    },
                    "count": {"$sum": 1}
                }}
            ]
            risk_distribution = list(self.documents_collection.aggregate(risk_pipeline))
            
            # Get average confidence score
            confidence_pipeline = [
                {"$group": {
                    "_id": None,
                    "avg_confidence": {"$avg": "$confidence_score"}
                }}
            ]
            confidence_result = list(self.documents_collection.aggregate(confidence_pipeline))
            avg_confidence = confidence_result[0]['avg_confidence'] if confidence_result else 0
            
            # Get processing trends (last 7 days)
            trends = self._get_processing_trends()
            
            stats = {
                'total_documents': total_documents,
                'processed_today': processed_today,
                'document_types': {item['_id']: item['count'] for item in doc_types},
                'risk_distribution': {item['_id']: item['count'] for item in risk_distribution},
                'average_confidence': round(avg_confidence, 3) if avg_confidence else 0,
                'processing_trends': trends,
                'last_updated': datetime.now().isoformat()
            }
            
            return stats
            
        except Exception as e:
            logger.error("Failed to get processing stats", error=str(e))
            return {
                'total_documents': 0,
                'processed_today': 0,
                'error': str(e)
            }

    def store_fraud_report(self, document_id: str, fraud_analysis: Dict[str, Any]):
        """Store fraud analysis report"""
        try:
            fraud_report = {
                'document_id': document_id,
                'fraud_analysis': fraud_analysis,
                'risk_score': fraud_analysis.get('overall_risk_score', 0),
                'risk_level': fraud_analysis.get('risk_level', 'unknown'),
                'created_at': datetime.now(),
                'status': 'active'
            }
            
            result = self.fraud_reports_collection.insert_one(fraud_report)
            report_id = str(result.inserted_id)
            
            # Update stats
            self._update_processing_stats('fraud_report_created')
            
            logger.info("Fraud report stored", 
                       document_id=document_id, report_id=report_id)
            
            return report_id
            
        except Exception as e:
            logger.error("Failed to store fraud report", 
                        document_id=document_id, error=str(e))
            raise

    def search_documents(self, query: Dict[str, Any], limit: int = 20) -> List[Dict[str, Any]]:
        """Search documents with various filters"""
        try:
            # Build MongoDB query
            mongo_query = {}
            
            if 'document_type' in query:
                mongo_query['classification.document_type'] = query['document_type']
            
            if 'date_from' in query:
                mongo_query['created_at'] = {'$gte': query['date_from']}
            
            if 'date_to' in query:
                if 'created_at' not in mongo_query:
                    mongo_query['created_at'] = {}
                mongo_query['created_at']['$lte'] = query['date_to']
            
            if 'min_confidence' in query:
                mongo_query['confidence_score'] = {'$gte': query['min_confidence']}
            
            if 'risk_level' in query:
                risk_ranges = {
                    'low': {'$lt': 0.4},
                    'medium': {'$gte': 0.4, '$lt': 0.7},
                    'high': {'$gte': 0.7}
                }
                if query['risk_level'] in risk_ranges:
                    mongo_query['fraud_score'] = risk_ranges[query['risk_level']]
            
            # Execute query
            cursor = self.documents_collection.find(mongo_query).limit(limit)
            documents = list(cursor)
            
            # Convert ObjectIds
            for doc in documents:
                doc['_id'] = str(doc['_id'])
            
            return documents
            
        except Exception as e:
            logger.error("Document search failed", error=str(e))
            return []

    def get_document_history(self, document_id: str) -> List[Dict[str, Any]]:
        """Get processing history for a document"""
        try:
            # Get analysis history
            analysis_history = list(self.analysis_collection.find(
                {"document_id": document_id}
            ).sort("created_at", -1))
            
            # Get fraud reports
            fraud_history = list(self.fraud_reports_collection.find(
                {"document_id": document_id}
            ).sort("created_at", -1))
            
            # Combine histories
            history = []
            
            for analysis in analysis_history:
                analysis['_id'] = str(analysis['_id'])
                analysis['event_type'] = 'analysis'
                history.append(analysis)
            
            for fraud_report in fraud_history:
                fraud_report['_id'] = str(fraud_report['_id'])
                fraud_report['event_type'] = 'fraud_report'
                history.append(fraud_report)
            
            # Sort by timestamp
            history.sort(key=lambda x: x.get('created_at', datetime.min), reverse=True)
            
            return history
            
        except Exception as e:
            logger.error("Failed to get document history", 
                        document_id=document_id, error=str(e))
            return []

    def create_application(self, application_data: Dict[str, Any]) -> str:
        """Create a new loan application"""
        try:
            application_data.update({
                'created_at': datetime.now(),
                'updated_at': datetime.now(),
                'status': 'initiated',
                'documents': []
            })
            
            result = self.applications_collection.insert_one(application_data)
            application_id = str(result.inserted_id)
            
            logger.info("Application created", application_id=application_id)
            return application_id
            
        except Exception as e:
            logger.error("Failed to create application", error=str(e))
            raise

    def link_document_to_application(self, document_id: str, application_id: str):
        """Link a document to a loan application"""
        try:
            # Update document with application_id
            self.documents_collection.update_one(
                {"_id": ObjectId(document_id)},
                {"$set": {"application_id": application_id, "updated_at": datetime.now()}}
            )
            
            # Update application with document reference
            self.applications_collection.update_one(
                {"_id": ObjectId(application_id)},
                {
                    "$push": {"documents": document_id},
                    "$set": {"updated_at": datetime.now()}
                }
            )
            
            logger.info("Document linked to application", 
                       document_id=document_id, application_id=application_id)
            
        except Exception as e:
            logger.error("Failed to link document to application", 
                        document_id=document_id, application_id=application_id, error=str(e))
            raise

    def _update_processing_stats(self, event_type: str):
        """Update processing statistics"""
        try:
            today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            
            self.processing_stats_collection.update_one(
                {"date": today, "event_type": event_type},
                {
                    "$inc": {"count": 1},
                    "$set": {"updated_at": datetime.now()}
                },
                upsert=True
            )
            
        except Exception as e:
            logger.error("Failed to update processing stats", event_type=event_type, error=str(e))

    def _get_processing_trends(self) -> List[Dict[str, Any]]:
        """Get processing trends for the last 7 days"""
        try:
            from datetime import timedelta
            
            # Get data for last 7 days
            start_date = datetime.now() - timedelta(days=7)
            start_date = start_date.replace(hour=0, minute=0, second=0, microsecond=0)
            
            pipeline = [
                {"$match": {
                    "date": {"$gte": start_date},
                    "event_type": "document_processed"
                }},
                {"$group": {
                    "_id": "$date",
                    "count": {"$sum": "$count"}
                }},
                {"$sort": {"_id": 1}}
            ]
            
            trend_data = list(self.processing_stats_collection.aggregate(pipeline))
            
            # Fill in missing dates with 0
            trends = []
            current_date = start_date
            
            for i in range(7):
                date_str = current_date.strftime('%Y-%m-%d')
                count = 0
                
                for item in trend_data:
                    if item['_id'].strftime('%Y-%m-%d') == date_str:
                        count = item['count']
                        break
                
                trends.append({
                    'date': date_str,
                    'count': count
                })
                
                current_date += timedelta(days=1)
            
            return trends
            
        except Exception as e:
            logger.error("Failed to get processing trends", error=str(e))
            return []

    def cleanup_old_data(self, days_to_keep: int = 30):
        """Cleanup old data beyond retention period"""
        try:
            from datetime import timedelta
            
            cutoff_date = datetime.now() - timedelta(days=days_to_keep)
            
            # Remove old processing stats
            result = self.processing_stats_collection.delete_many(
                {"date": {"$lt": cutoff_date}}
            )
            
            logger.info("Cleaned up old data", 
                       cutoff_date=cutoff_date, deleted_stats=result.deleted_count)
            
        except Exception as e:
            logger.error("Failed to cleanup old data", error=str(e))

    def close_connections(self):
        """Close database connections"""
        try:
            if self.mongo_client:
                self.mongo_client.close()
            
            if self.redis_client:
                self.redis_client.close()
            
            logger.info("Database connections closed")
            
        except Exception as e:
            logger.error("Error closing database connections", error=str(e))
