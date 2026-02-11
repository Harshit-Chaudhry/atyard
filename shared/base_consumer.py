"""
ATYard Base Kafka Consumer
Reusable consumer class for consuming events from Kafka
"""

import json
import logging
from typing import Callable, List, Optional, Dict, Any
from kafka import KafkaConsumer
from kafka.errors import KafkaError

from config.settings import settings
from config.kafka_config import get_consumer_config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BaseEventConsumer:
    """
    Base Kafka consumer for consuming events
    
    Features:
    - Automatic JSON deserialization
    - Manual offset management
    - Error handling
    - Message processing callback
    """
    
    def __init__(
        self,
        topics: List[str],
        group_id: str,
        auto_commit: bool = False
    ):
        """
        Initialize Kafka consumer
        
        Args:
            topics: List of topics to subscribe to
            group_id: Consumer group ID
            auto_commit: Whether to auto-commit offsets
        """
        try:
            consumer_config = get_consumer_config(
                group_id=group_id,
                enable_auto_commit=auto_commit
            )
            
            # Override deserializers for JSON
            consumer_config['value_deserializer'] = lambda v: json.loads(v.decode('utf-8'))
            consumer_config['key_deserializer'] = lambda k: k.decode('utf-8') if k else None
            
            self.consumer = KafkaConsumer(*topics, **consumer_config)
            self.topics = topics
            self.group_id = group_id
            
            logger.info(
                f"Kafka consumer initialized: "
                f"topics={topics}, group_id={group_id}"
            )
            
        except Exception as e:
            logger.error(f"Failed to initialize Kafka consumer: {e}")
            raise
    
    def consume_messages(
        self,
        message_handler: Callable[[Dict[str, Any]], bool],
        max_messages: Optional[int] = None,
        timeout_ms: int = 1000
    ):
        """
        Consume messages and process them with handler
        
        Args:
            message_handler: Function to process each message
                            Should return True if successful, False otherwise
            max_messages: Maximum number of messages to process (None = infinite)
            timeout_ms: Poll timeout in milliseconds
        """
        message_count = 0
        
        try:
            logger.info(f"Starting to consume messages from {self.topics}")
            
            for message in self.consumer:
                try:
                    # Extract message data
                    event_data = message.value
                    
                    logger.debug(
                        f"Received message: "
                        f"topic={message.topic}, "
                        f"partition={message.partition}, "
                        f"offset={message.offset}, "
                        f"key={message.key}"
                    )
                    
                    # Process message with handler
                    success = message_handler(event_data)
                    
                    if success:
                        # Commit offset if processing successful
                        self.consumer.commit()
                        message_count += 1
                        
                        logger.debug(
                            f"Message processed successfully: "
                            f"event_id={event_data.get('event_id')}"
                        )
                    else:
                        logger.warning(
                            f"Message processing failed: "
                            f"event_id={event_data.get('event_id')}"
                        )
                        # Don't commit - will be reprocessed
                    
                    # Check if max messages reached
                    if max_messages and message_count >= max_messages:
                        logger.info(f"Max messages ({max_messages}) reached")
                        break
                        
                except json.JSONDecodeError as e:
                    logger.error(f"JSON decode error: {e}")
                    # Skip malformed message
                    self.consumer.commit()
                    
                except Exception as e:
                    logger.error(f"Error processing message: {e}")
                    # Don't commit - will retry
                    
        except KeyboardInterrupt:
            logger.info("Consumer interrupted by user")
            
        except Exception as e:
            logger.error(f"Consumer error: {e}")
            raise
            
        finally:
            logger.info(f"Total messages processed: {message_count}")
    
    def consume_batch(
        self,
        batch_handler: Callable[[List[Dict[str, Any]]], bool],
        max_records: int = 100,
        timeout_ms: int = 1000
    ):
        """
        Consume messages in batches
        
        Args:
            batch_handler: Function to process batch of messages
                          Should return True if successful
            max_records: Maximum records per batch
            timeout_ms: Poll timeout
        """
        try:
            logger.info(f"Starting batch consumption from {self.topics}")
            
            while True:
                # Poll for messages
                message_batch = self.consumer.poll(
                    timeout_ms=timeout_ms,
                    max_records=max_records
                )
                
                if not message_batch:
                    continue
                
                # Collect all messages from all partitions
                messages = []
                for topic_partition, records in message_batch.items():
                    for record in records:
                        messages.append(record.value)
                
                if messages:
                    logger.info(f"Processing batch of {len(messages)} messages")
                    
                    # Process batch
                    success = batch_handler(messages)
                    
                    if success:
                        # Commit offsets for entire batch
                        self.consumer.commit()
                        logger.info(f"Batch processed successfully")
                    else:
                        logger.warning(f"Batch processing failed")
                        
        except KeyboardInterrupt:
            logger.info("Batch consumer interrupted by user")
            
        except Exception as e:
            logger.error(f"Batch consumer error: {e}")
            raise
    
    def seek_to_beginning(self):
        """Seek to the beginning of all partitions"""
        self.consumer.seek_to_beginning()
        logger.info("Seeked to beginning of all partitions")
    
    def seek_to_end(self):
        """Seek to the end of all partitions"""
        self.consumer.seek_to_end()
        logger.info("Seeked to end of all partitions")
    
    def close(self):
        """Close the consumer"""
        try:
            self.consumer.close()
            logger.info("Consumer closed successfully")
        except Exception as e:
            logger.error(f"Error closing consumer: {e}")
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - ensures consumer is closed"""
        self.close()


# Example usage
if __name__ == "__main__":
    # Example message handler
    def handle_message(event_data: Dict[str, Any]) -> bool:
        """Process a single event"""
        print(f"Processing event: {event_data.get('event_type')}")
        print(f"Event ID: {event_data.get('event_id')}")
        print(f"Data: {event_data.get('data')}")
        return True
    
    # Create consumer
    consumer = BaseEventConsumer(
        topics=['container-events'],
        group_id='test-consumer',
        auto_commit=False
    )
    
    # Consume messages
    try:
        consumer.consume_messages(handle_message)
    finally:
        consumer.close()
