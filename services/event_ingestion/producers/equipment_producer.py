"""
Equipment Event Producer
Publishes events for equipment GPS updates and status changes
"""

import logging
from datetime import datetime
from typing import Optional
from uuid import uuid4

from shared.base_producer import EventPublisher
from shared.events import EquipmentGPSUpdateEvent, EquipmentStatusChangedEvent

logger = logging.getLogger(__name__)


class EquipmentEventProducer:
    """
    Producer for equipment-related events
    Handles GPS updates, status changes, and maintenance events
    """
    
    def __init__(self):
        self.publisher = EventPublisher()
    
    def publish_gps_update(
        self,
        equipment_id: str,
        latitude: float,
        longitude: float,
        speed_kmh: Optional[float] = None,
        heading: Optional[float] = None,
        current_location: Optional[str] = None,
        battery_level: Optional[int] = None,
        fuel_level: Optional[int] = None,
        correlation_id: Optional[str] = None
    ) -> bool:
        """
        Publish equipment GPS location update
        
        Args:
            equipment_id: Equipment identifier (e.g., RTG_01)
            latitude: GPS latitude
            longitude: GPS longitude
            speed_kmh: Current speed in km/h (optional)
            heading: Direction in degrees (optional)
            current_location: Block ID if known (optional)
            battery_level: Battery percentage (optional)
            fuel_level: Fuel percentage (optional)
            correlation_id: Correlation ID (optional)
            
        Returns:
            bool: True if published successfully
        """
        try:
            event = EquipmentGPSUpdateEvent(
                event_id=uuid4(),
                entity_id=equipment_id,
                correlation_id=uuid4() if correlation_id is None else correlation_id,
                timestamp=datetime.utcnow(),
                data={
                    "equipment_id": equipment_id,
                    "gps": {
                        "latitude": latitude,
                        "longitude": longitude,
                        "timestamp": datetime.utcnow().isoformat()
                    },
                    "speed_kmh": speed_kmh,
                    "heading": heading,
                    "current_location": current_location,
                    "battery_level_pct": battery_level,
                    "fuel_level_pct": fuel_level
                },
                metadata={
                    "producer_service": "equipment-event-producer",
                    "producer_version": "1.0.0"
                }
            )
            
            event_dict = event.model_dump(mode='json')
            success = self.publisher.publish_equipment_event(event_dict)
            
            if success:
                logger.debug(
                    f"GPS update published: equipment_id={equipment_id}, "
                    f"location=({latitude}, {longitude})"
                )
            
            return success
            
        except Exception as e:
            logger.error(f"Error publishing GPS update: {e}")
            return False
    
    def publish_status_change(
        self,
        equipment_id: str,
        old_status: str,
        new_status: str,
        reason: Optional[str] = None,
        current_task_id: Optional[int] = None,
        operator_id: Optional[str] = None,
        correlation_id: Optional[str] = None
    ) -> bool:
        """
        Publish equipment status change event
        
        Args:
            equipment_id: Equipment identifier
            old_status: Previous status (IDLE, BUSY, CHARGING, MAINTENANCE, etc.)
            new_status: New status
            reason: Reason for status change (optional)
            current_task_id: Associated task ID (optional)
            operator_id: Operator who made the change (optional)
            correlation_id: Correlation ID (optional)
            
        Returns:
            bool: True if published successfully
        """
        try:
            event = EquipmentStatusChangedEvent(
                event_id=uuid4(),
                entity_id=equipment_id,
                correlation_id=uuid4() if correlation_id is None else correlation_id,
                timestamp=datetime.utcnow(),
                data={
                    "equipment_id": equipment_id,
                    "old_status": old_status,
                    "new_status": new_status,
                    "reason": reason,
                    "current_task_id": current_task_id,
                    "operator_id": operator_id,
                    "changed_at": datetime.utcnow().isoformat()
                },
                metadata={
                    "producer_service": "equipment-event-producer",
                    "producer_version": "1.0.0"
                }
            )
            
            event_dict = event.model_dump(mode='json')
            success = self.publisher.publish_equipment_event(event_dict)
            
            if success:
                logger.info(
                    f"Status change published: equipment_id={equipment_id}, "
                    f"{old_status} → {new_status}"
                )
            
            return success
            
        except Exception as e:
            logger.error(f"Error publishing status change: {e}")
            return False
    
    def publish_battery_alert(
        self,
        equipment_id: str,
        battery_level: int,
        alert_type: str = "LOW_BATTERY",
        correlation_id: Optional[str] = None
    ) -> bool:
        """
        Publish battery level alert
        
        Args:
            equipment_id: Equipment identifier
            battery_level: Current battery percentage
            alert_type: Type of alert (LOW_BATTERY, CRITICAL_BATTERY)
            correlation_id: Correlation ID (optional)
            
        Returns:
            bool: True if published successfully
        """
        try:
            event_data = {
                "event_id": str(uuid4()),
                "event_type": "EQUIPMENT_BATTERY_ALERT",
                "event_source": "EQUIPMENT_GPS",
                "timestamp": datetime.utcnow().isoformat(),
                "entity_type": "EQUIPMENT",
                "entity_id": equipment_id,
                "correlation_id": correlation_id or str(uuid4()),
                "data": {
                    "equipment_id": equipment_id,
                    "battery_level_pct": battery_level,
                    "alert_type": alert_type,
                    "timestamp": datetime.utcnow().isoformat()
                }
            }
            
            success = self.publisher.publish_equipment_event(event_data)
            
            if success:
                logger.warning(
                    f"Battery alert published: equipment_id={equipment_id}, "
                    f"level={battery_level}%, type={alert_type}"
                )
            
            return success
            
        except Exception as e:
            logger.error(f"Error publishing battery alert: {e}")
            return False
    
    def publish_maintenance_required(
        self,
        equipment_id: str,
        maintenance_type: str,
        hours_until_due: int,
        severity: str = "NORMAL",
        correlation_id: Optional[str] = None
    ) -> bool:
        """
        Publish maintenance required event
        
        Args:
            equipment_id: Equipment identifier
            maintenance_type: Type of maintenance needed
            hours_until_due: Hours until maintenance is due
            severity: NORMAL, URGENT, CRITICAL
            correlation_id: Correlation ID (optional)
            
        Returns:
            bool: True if published successfully
        """
        try:
            event_data = {
                "event_id": str(uuid4()),
                "event_type": "EQUIPMENT_MAINTENANCE_REQUIRED",
                "event_source": "EQUIPMENT_GPS",
                "timestamp": datetime.utcnow().isoformat(),
                "entity_type": "EQUIPMENT",
                "entity_id": equipment_id,
                "correlation_id": correlation_id or str(uuid4()),
                "data": {
                    "equipment_id": equipment_id,
                    "maintenance_type": maintenance_type,
                    "hours_until_due": hours_until_due,
                    "severity": severity,
                    "timestamp": datetime.utcnow().isoformat()
                }
            }
            
            success = self.publisher.publish_equipment_event(event_data)
            
            if success:
                logger.info(
                    f"Maintenance alert published: equipment_id={equipment_id}, "
                    f"type={maintenance_type}, due_in={hours_until_due}h"
                )
            
            return success
            
        except Exception as e:
            logger.error(f"Error publishing maintenance alert: {e}")
            return False
    
    def close(self):
        """Close the publisher"""
        self.publisher.close()


# Example usage
if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    producer = EquipmentEventProducer()
    
    try:
        # Publish GPS update
        producer.publish_gps_update(
            equipment_id="RTG_01",
            latitude=21.1458,
            longitude=79.0882,
            speed_kmh=5.5,
            current_location="BLOCK_A1",
            battery_level=85
        )
        
        # Publish status change
        producer.publish_status_change(
            equipment_id="RTG_01",
            old_status="IDLE",
            new_status="BUSY",
            reason="Assigned to task",
            current_task_id=12345,
            operator_id="OP001"
        )
        
        print("✓ Equipment events published successfully!")
        
    finally:
        producer.close()
