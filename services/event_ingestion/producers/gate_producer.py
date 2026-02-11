"""
Gate Event Producer
Publishes events when containers arrive at the gate
"""

import logging
from datetime import datetime
from typing import Optional, Dict, Any
from uuid import uuid4

from shared.base_producer import EventPublisher
from shared.events import GateContainerArrivedEvent, EventSource

logger = logging.getLogger(__name__)


class GateEventProducer:
    """
    Producer for gate-related events
    Handles container arrivals, truck entries/exits
    """
    
    def __init__(self):
        self.publisher = EventPublisher()
    
    def publish_container_arrival(
        self,
        container_id: str,
        size: str,
        container_type: str,
        weight_kg: int,
        priority: int = 2,
        destination_type: str = "IMPORT",
        cargo_type: Optional[str] = None,
        temperature_required: Optional[int] = None,
        hazmat_class: Optional[str] = None,
        vessel_name: Optional[str] = None,
        truck_id: Optional[str] = None,
        booking_number: Optional[str] = None,
        correlation_id: Optional[str] = None
    ) -> bool:
        """
        Publish container arrival event
        
        Args:
            container_id: Unique container number (e.g., MAEU123456)
            size: Container size (20FT, 40FT, 45FT)
            container_type: Type (DRY, REEFER, HAZMAT, OOG, etc.)
            weight_kg: Container weight in kg
            priority: Priority level (1=URGENT, 2=NORMAL, 3=LOW)
            destination_type: EXPORT, IMPORT, TRANSHIP, EMPTY
            cargo_type: Type of cargo (optional)
            temperature_required: Required temperature for reefers (optional)
            hazmat_class: Hazmat classification (optional)
            vessel_name: Associated vessel (optional)
            truck_id: Truck that delivered container (optional)
            booking_number: Booking reference (optional)
            correlation_id: ID to correlate related events (optional)
            
        Returns:
            bool: True if published successfully
        """
        try:
            # Create event
            event = GateContainerArrivedEvent(
                event_id=uuid4(),
                entity_id=container_id,
                correlation_id=uuid4() if correlation_id is None else correlation_id,
                timestamp=datetime.utcnow(),
                data={
                    "container_id": container_id,
                    "size": size,
                    "type": container_type,
                    "weight_kg": weight_kg,
                    "priority": priority,
                    "destination_type": destination_type,
                    "cargo_type": cargo_type,
                    "temperature_required": temperature_required,
                    "hazmat_class": hazmat_class,
                    "vessel_name": vessel_name,
                    "truck_id": truck_id,
                    "booking_number": booking_number,
                    "arrival_timestamp": datetime.utcnow().isoformat(),
                    "current_location": "GATE"
                },
                metadata={
                    "producer_service": "gate-event-producer",
                    "producer_version": "1.0.0",
                    "environment": "production"
                }
            )
            
            # Convert to dict
            event_dict = event.model_dump(mode='json')
            
            # Publish to Kafka
            success = self.publisher.publish_container_event(event_dict)
            
            if success:
                logger.info(
                    f"Container arrival event published: "
                    f"container_id={container_id}, "
                    f"event_id={event.event_id}"
                )
            else:
                logger.error(
                    f"Failed to publish container arrival: "
                    f"container_id={container_id}"
                )
            
            return success
            
        except Exception as e:
            logger.error(f"Error publishing container arrival event: {e}")
            return False
    
    def publish_truck_entry(
        self,
        truck_id: str,
        driver_name: str,
        license_plate: str,
        containers: list,
        correlation_id: Optional[str] = None
    ) -> bool:
        """
        Publish truck entry event
        
        Args:
            truck_id: Truck identifier
            driver_name: Driver name
            license_plate: Truck license plate
            containers: List of container IDs on truck
            correlation_id: Correlation ID (optional)
            
        Returns:
            bool: True if successful
        """
        try:
            event_data = {
                "event_id": str(uuid4()),
                "event_type": "GATE_TRUCK_ENTERED",
                "event_source": EventSource.GATE_SYSTEM.value,
                "timestamp": datetime.utcnow().isoformat(),
                "entity_type": "TRUCK",
                "entity_id": truck_id,
                "correlation_id": correlation_id or str(uuid4()),
                "data": {
                    "truck_id": truck_id,
                    "driver_name": driver_name,
                    "license_plate": license_plate,
                    "containers": containers,
                    "entry_timestamp": datetime.utcnow().isoformat()
                },
                "metadata": {
                    "producer_service": "gate-event-producer",
                    "producer_version": "1.0.0"
                }
            }
            
            success = self.publisher.publish_container_event(event_data)
            
            if success:
                logger.info(f"Truck entry event published: truck_id={truck_id}")
            
            return success
            
        except Exception as e:
            logger.error(f"Error publishing truck entry event: {e}")
            return False
    
    def publish_truck_exit(
        self,
        truck_id: str,
        containers: list,
        correlation_id: Optional[str] = None
    ) -> bool:
        """
        Publish truck exit event
        
        Args:
            truck_id: Truck identifier
            containers: List of container IDs on truck
            correlation_id: Correlation ID (optional)
            
        Returns:
            bool: True if successful
        """
        try:
            event_data = {
                "event_id": str(uuid4()),
                "event_type": "GATE_TRUCK_EXITED",
                "event_source": EventSource.GATE_SYSTEM.value,
                "timestamp": datetime.utcnow().isoformat(),
                "entity_type": "TRUCK",
                "entity_id": truck_id,
                "correlation_id": correlation_id or str(uuid4()),
                "data": {
                    "truck_id": truck_id,
                    "containers": containers,
                    "exit_timestamp": datetime.utcnow().isoformat()
                }
            }
            
            success = self.publisher.publish_container_event(event_data)
            
            if success:
                logger.info(f"Truck exit event published: truck_id={truck_id}")
            
            return success
            
        except Exception as e:
            logger.error(f"Error publishing truck exit event: {e}")
            return False
    
    def close(self):
        """Close the publisher"""
        self.publisher.close()


# Example usage
if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create producer
    producer = GateEventProducer()
    
    try:
        # Publish a container arrival
        success = producer.publish_container_arrival(
            container_id="MAEU123456",
            size="40FT",
            container_type="DRY",
            weight_kg=25000,
            priority=2,
            destination_type="IMPORT",
            cargo_type="ELECTRONICS",
            truck_id="TRK001",
            booking_number="BK123456"
        )
        
        if success:
            print("✓ Container arrival event published successfully!")
        else:
            print("✗ Failed to publish event")
            
    finally:
        producer.close()
