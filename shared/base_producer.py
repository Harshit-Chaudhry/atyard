"""
ATYard Base Kafka Producer
Reusable producer class for publishing events to Kafka
"""

import json
import logging
from typing import Optional, Dict, Any
from uuid import uuid4
from datetime import datetime
from kafka import KafkaProducer
from kafka.errors import KafkaError

from config.settings import settings
from config.kafka_config import get_producer_config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BaseEventProducer:
    """
    Base Kafka producer for publishing events
    
    Features:
    - Automatic serialization to JSON
    - Error handling and retries
    - Event ID generation
    - Correlation tracking
    """
    
    def __init__(self):
        """Initialize Kafka producer"""
        try:
            producer_config = get_producer_config()
            
            # Override serializers for JSON
            producer_config['value_serializer'] = lambda v: json.dumps(v).encode('utf-8')
            producer_config['key_serializer'] = lambda k: k.encode('utf-8') if k else None
            
            self.producer = KafkaProducer(**producer_config)
            logger.info("Kafka producer initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Kafka producer: {e}")
            raise
    
    def publish_event(
        self,
        topic: str,
        event_data: Dict[str, Any],
        key: Optional[str] = None,
        headers: Optional[Dict[str, str]] = None
    ) -> bool:
        """
        Publish an event to Kafka topic
        
        Args:
            topic: Kafka topic name
            event_data: Event data dictionary
            key: Optional message key for partitioning
            headers: Optional message headers
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Ensure event has required fields
            if 'event_id' not in event_data:
                event_data['event_id'] = str(uuid4())
            
            if 'timestamp' not in event_data:
                event_data['timestamp'] = datetime.utcnow().isoformat()
            
            # Convert headers to bytes
            kafka_headers = None
            if headers:
                kafka_headers = [(k, v.encode('utf-8')) for k, v in headers.items()]
            
            # Send to Kafka
            future = self.producer.send(
                topic=topic,
                value=event_data,
                key=key,
                headers=kafka_headers
            )
            
            # Wait for confirmation (with timeout)
            record_metadata = future.get(timeout=10)
            
            logger.info(
                f"Event published successfully: "
                f"topic={record_metadata.topic}, "
                f"partition={record_metadata.partition}, "
                f"offset={record_metadata.offset}, "
                f"event_id={event_data.get('event_id')}"
            )
            
            return True
            
        except KafkaError as e:
            logger.error(f"Kafka error publishing event: {e}")
            return False
            
        except Exception as e:
            logger.error(f"Unexpected error publishing event: {e}")
            return False
    
    def publish_event_async(
        self,
        topic: str,
        event_data: Dict[str, Any],
        key: Optional[str] = None,
        callback=None
    ):
        """
        Publish event asynchronously (fire and forget)
        
        Args:
            topic: Kafka topic name
            event_data: Event data dictionary
            key: Optional message key
            callback: Optional callback function(record_metadata, exception)
        """
        try:
            # Ensure event has required fields
            if 'event_id' not in event_data:
                event_data['event_id'] = str(uuid4())
            
            if 'timestamp' not in event_data:
                event_data['timestamp'] = datetime.utcnow().isoformat()
            
            # Send asynchronously
            future = self.producer.send(
                topic=topic,
                value=event_data,
                key=key
            )
            
            # Add callback if provided
            if callback:
                future.add_callback(callback)
            else:
                # Default callback
                future.add_callback(self._on_send_success)
            
            # Add error callback
            future.add_errback(self._on_send_error)
            
        except Exception as e:
            logger.error(f"Error publishing async event: {e}")
    
    def _on_send_success(self, record_metadata):
        """Default success callback"""
        logger.debug(
            f"Event sent: topic={record_metadata.topic}, "
            f"partition={record_metadata.partition}, "
            f"offset={record_metadata.offset}"
        )
    
    def _on_send_error(self, exception):
        """Default error callback"""
        logger.error(f"Event send failed: {exception}")
    
    def flush(self, timeout: Optional[float] = None):
        """
        Flush pending messages
        
        Args:
            timeout: Maximum time to wait (seconds)
        """
        try:
            self.producer.flush(timeout=timeout)
            logger.info("Producer flushed successfully")
        except Exception as e:
            logger.error(f"Error flushing producer: {e}")
    
    def close(self, timeout: Optional[float] = None):
        """
        Close the producer
        
        Args:
            timeout: Maximum time to wait for pending messages (seconds)
        """
        try:
            self.producer.close(timeout=timeout)
            logger.info("Producer closed successfully")
        except Exception as e:
            logger.error(f"Error closing producer: {e}")
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - ensures producer is closed"""
        self.close()


class EventPublisher:
    """
    High-level event publisher with topic routing
    """
    
    def __init__(self):
        self.producer = BaseEventProducer()
    
    def publish_container_event(self, event_data: Dict[str, Any]) -> bool:
        """Publish container-related event"""
        return self.producer.publish_event(
            topic=settings.topic_container_events,
            event_data=event_data,
            key=event_data.get('entity_id')  # Partition by container ID
        )
    
    def publish_equipment_event(self, event_data: Dict[str, Any]) -> bool:
        """Publish equipment-related event"""
        return self.producer.publish_event(
            topic=settings.topic_equipment_events,
            event_data=event_data,
            key=event_data.get('entity_id')  # Partition by equipment ID
        )
    
    def publish_task_event(self, event_data: Dict[str, Any]) -> bool:
        """Publish task-related event"""
        return self.producer.publish_event(
            topic=settings.topic_task_events,
            event_data=event_data,
            key=str(event_data.get('entity_id'))  # Partition by task ID
        )
    
    def publish_decision_event(self, event_data: Dict[str, Any]) -> bool:
        """Publish decision-related event"""
        return self.producer.publish_event(
            topic=settings.topic_decision_events,
            event_data=event_data
        )
    
    def publish_ml_event(self, event_data: Dict[str, Any]) -> bool:
        """Publish ML-related event"""
        return self.producer.publish_event(
            topic=settings.topic_ml_events,
            event_data=event_data
        )
    
    def publish_exception_event(self, event_data: Dict[str, Any]) -> bool:
        """Publish exception/error event"""
        return self.producer.publish_event(
            topic=settings.topic_exception_events,
            event_data=event_data
        )
    
    def close(self):
        """Close the producer"""
        self.producer.close()
