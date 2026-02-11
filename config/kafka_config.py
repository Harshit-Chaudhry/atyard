"""
ATYard Kafka Configuration
Producer and Consumer configuration
"""

from typing import Dict, Any
from config.settings import settings


# ============================================================
# PRODUCER CONFIGURATION
# ============================================================

def get_producer_config() -> Dict[str, Any]:
    """
    Get Kafka producer configuration
    
    Returns:
        Dict with Kafka producer settings
    """
    return {
        'bootstrap_servers': settings.kafka_servers_list,
        'security_protocol': settings.kafka_security_protocol,
        'acks': 'all',  # Wait for all replicas to acknowledge
        'retries': 3,  # Retry failed sends
        'max_in_flight_requests_per_connection': 1,  # Ensure ordering
        'compression_type': 'snappy',  # Compress messages
        'linger_ms': 10,  # Batch messages for 10ms
        'batch_size': 16384,  # 16KB batch size
        'buffer_memory': 33554432,  # 32MB buffer
        'max_request_size': 1048576,  # 1MB max message size
        'request_timeout_ms': 30000,  # 30 second timeout
        'key_serializer': lambda k: k.encode('utf-8') if k else None,
        'value_serializer': lambda v: v.encode('utf-8') if isinstance(v, str) else v,
    }


# ============================================================
# CONSUMER CONFIGURATION
# ============================================================

def get_consumer_config(group_id: str, **kwargs) -> Dict[str, Any]:
    """
    Get Kafka consumer configuration
    
    Args:
        group_id: Consumer group ID
        **kwargs: Additional configuration overrides
    
    Returns:
        Dict with Kafka consumer settings
    """
    config = {
        'bootstrap_servers': settings.kafka_servers_list,
        'security_protocol': settings.kafka_security_protocol,
        'group_id': group_id,
        'auto_offset_reset': settings.kafka_auto_offset_reset,
        'enable_auto_commit': settings.kafka_enable_auto_commit,
        'max_poll_records': settings.kafka_max_poll_records,
        'max_poll_interval_ms': 300000,  # 5 minutes
        'session_timeout_ms': 10000,  # 10 seconds
        'heartbeat_interval_ms': 3000,  # 3 seconds
        'fetch_min_bytes': 1,
        'fetch_max_wait_ms': 500,
        'key_deserializer': lambda k: k.decode('utf-8') if k else None,
        'value_deserializer': lambda v: v.decode('utf-8') if isinstance(v, bytes) else v,
    }
    
    # Override with any provided kwargs
    config.update(kwargs)
    
    return config


# ============================================================
# CONSUMER GROUP IDS
# ============================================================

CONSUMER_GROUPS = {
    'DIGITAL_TWIN': 'digital-twin-group',
    'ML_PREDICTION': 'ml-prediction-group',
    'RULES_ENGINE': 'rules-engine-group',
    'DECISION_ENGINE': 'decision-engine-group',
    'TASK_ORCHESTRATOR': 'task-orchestrator-group',
    'EQUIPMENT_DISPATCHER': 'equipment-dispatcher-group',
    'FEEDBACK_ANALYZER': 'feedback-analyzer-group',
}


# ============================================================
# TOPIC CONFIGURATION
# ============================================================

TOPICS = {
    'CONTAINER_EVENTS': settings.topic_container_events,
    'EQUIPMENT_EVENTS': settings.topic_equipment_events,
    'TASK_EVENTS': settings.topic_task_events,
    'DECISION_EVENTS': settings.topic_decision_events,
    'ML_EVENTS': settings.topic_ml_events,
    'FEEDBACK_EVENTS': settings.topic_feedback_events,
    'EXCEPTION_EVENTS': settings.topic_exception_events,
    'TWIN_STATE_EVENTS': settings.topic_twin_state_events,
    'RULES_EVENTS': settings.topic_rules_events,
    'DLQ_EVENTS': settings.topic_dlq_events,
}


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_topic(topic_name: str) -> str:
    """
    Get topic name from TOPICS dictionary
    
    Args:
        topic_name: Topic key (e.g., 'CONTAINER_EVENTS')
    
    Returns:
        Actual topic name
    
    Raises:
        KeyError: If topic name not found
    """
    if topic_name not in TOPICS:
        raise KeyError(f"Topic '{topic_name}' not found in TOPICS configuration")
    
    return TOPICS[topic_name]


def get_consumer_group(service_name: str) -> str:
    """
    Get consumer group ID for a service
    
    Args:
        service_name: Service key (e.g., 'DIGITAL_TWIN')
    
    Returns:
        Consumer group ID
    
    Raises:
        KeyError: If service name not found
    """
    if service_name not in CONSUMER_GROUPS:
        raise KeyError(f"Service '{service_name}' not found in CONSUMER_GROUPS")
    
    return CONSUMER_GROUPS[service_name]
