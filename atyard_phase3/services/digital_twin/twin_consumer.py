"""
ATYard Digital Twin - Event Consumer
Listens to Kafka and updates the in-memory state in real-time
"""

import json
import logging
import threading
from datetime import datetime
from typing import Dict, Any

from kafka import KafkaConsumer

from services.digital_twin.twin_state import YardState, ContainerState
from config.kafka_config import get_consumer_config, CONSUMER_GROUPS, TOPICS

logger = logging.getLogger(__name__)


class TwinEventConsumer:
    """
    Consumes Kafka events and updates the Digital Twin state.

    Handles:
    - GATE_CONTAINER_ARRIVED    → add container to state
    - TWIN_CONTAINER_MOVED      → move container to new block
    - TWIN_CONTAINER_REMOVED    → remove departed container
    - EQUIPMENT_GPS_UPDATE      → update equipment location
    - EQUIPMENT_STATUS_CHANGED  → update equipment status
    - TASK_COMPLETED            → update occupancy
    """

    def __init__(self, state: YardState):
        self.state = state
        self._running = False
        self._thread = None

        # Map event types to handler methods
        self.handlers = {
            "GATE_CONTAINER_ARRIVED":       self._handle_container_arrived,
            "GATE_TRUCK_EXITED":            self._handle_truck_exited,
            "TWIN_CONTAINER_MOVED":         self._handle_container_moved,
            "TWIN_CONTAINER_REMOVED":       self._handle_container_removed,
            "EQUIPMENT_GPS_UPDATE":         self._handle_equipment_gps,
            "EQUIPMENT_STATUS_CHANGED":     self._handle_equipment_status,
            "TASK_COMPLETED":               self._handle_task_completed,
            "DECISION_STORAGE_LOCATION_SELECTED": self._handle_storage_decided,
        }

        logger.info("TwinEventConsumer initialized")

    def start(self):
        """Start consuming in a background thread"""
        self._running = True
        self._thread = threading.Thread(target=self._consume_loop, daemon=True)
        self._thread.start()
        logger.info("TwinEventConsumer started in background thread")

    def stop(self):
        """Stop consuming"""
        self._running = False
        if self._thread:
            self._thread.join(timeout=5)
        logger.info("TwinEventConsumer stopped")

    def _consume_loop(self):
        """Main Kafka consumption loop - runs in background"""
        topics = [
            TOPICS['CONTAINER_EVENTS'],
            TOPICS['EQUIPMENT_EVENTS'],
            TOPICS['TASK_EVENTS'],
            TOPICS['TWIN_STATE_EVENTS'],
        ]

        config = get_consumer_config(
            group_id=CONSUMER_GROUPS['DIGITAL_TWIN'],
            enable_auto_commit=False
        )
        config['value_deserializer'] = lambda v: json.loads(v.decode('utf-8'))
        config['key_deserializer'] = lambda k: k.decode('utf-8') if k else None

        consumer = KafkaConsumer(*topics, **config)

        logger.info(f"Consuming from topics: {topics}")

        while self._running:
            try:
                messages = consumer.poll(timeout_ms=500, max_records=100)

                for topic_partition, records in messages.items():
                    for record in records:
                        self._process_message(record.value)

                if messages:
                    consumer.commit()

            except Exception as e:
                logger.error(f"Consumer loop error: {e}")

        consumer.close()

    def _process_message(self, event: Dict[str, Any]):
        """Route event to the correct handler"""
        event_type = event.get('event_type', '')
        handler = self.handlers.get(event_type)

        if handler:
            try:
                handler(event)
                logger.debug(f"Processed: {event_type} | {event.get('entity_id')}")
            except Exception as e:
                logger.error(f"Handler error for {event_type}: {e}")
        else:
            logger.debug(f"No handler for event type: {event_type}")

    # ─────────────────────────────────────────
    # EVENT HANDLERS
    # ─────────────────────────────────────────

    def _handle_container_arrived(self, event: Dict[str, Any]):
        """Container arrived at gate → add to state"""
        data = event.get('data', {})
        container_id = data.get('container_id')
        if not container_id:
            return

        # Don't add if already exists
        if container_id in self.state.containers:
            return

        container = ContainerState(
            container_id=container_id,
            size=data.get('size', '40FT'),
            type=data.get('type', 'DRY'),
            weight_kg=data.get('weight_kg', 0),
            priority=data.get('priority', 2),
            status='ARRIVED',
            destination_type=data.get('destination_type', 'IMPORT'),
            current_location='GATE',
            current_position=None,
            arrival_timestamp=datetime.utcnow(),
            cargo_type=data.get('cargo_type'),
            temperature_required=data.get('temperature_required'),
            hazmat_class=data.get('hazmat_class'),
            vessel_name=data.get('vessel_name'),
            truck_id=data.get('truck_id'),
            booking_number=data.get('booking_number'),
        )
        self.state.add_container(container)

    def _handle_container_moved(self, event: Dict[str, Any]):
        """Container moved to a block"""
        data = event.get('data', {})
        self.state.move_container(
            container_id=data.get('container_id'),
            new_location=data.get('to_location'),
            new_position=data.get('to_position'),
        )

    def _handle_container_removed(self, event: Dict[str, Any]):
        """Container left the yard"""
        container_id = event.get('entity_id') or event.get('data', {}).get('container_id')
        if container_id:
            self.state.remove_container(container_id)

    def _handle_truck_exited(self, event: Dict[str, Any]):
        """Truck exited - mark its containers as departed if EXPORT"""
        data = event.get('data', {})
        for cid in data.get('containers', []):
            container = self.state.get_container(cid)
            if container and container.destination_type == 'EXPORT':
                self.state.remove_container(cid)

    def _handle_equipment_gps(self, event: Dict[str, Any]):
        """Equipment GPS update"""
        data = event.get('data', {})
        equipment_id = data.get('equipment_id')
        gps = data.get('gps', {})

        if equipment_id:
            self.state.update_equipment_location(
                equipment_id=equipment_id,
                location=data.get('current_location'),
                latitude=gps.get('latitude'),
                longitude=gps.get('longitude'),
                speed_kmh=data.get('speed_kmh'),
            )
            # Update power levels if provided
            if data.get('battery_level_pct') is not None or data.get('fuel_level_pct') is not None:
                self.state.update_equipment_power(
                    equipment_id=equipment_id,
                    battery=data.get('battery_level_pct'),
                    fuel=data.get('fuel_level_pct'),
                )

    def _handle_equipment_status(self, event: Dict[str, Any]):
        """Equipment status changed"""
        data = event.get('data', {})
        equipment_id = data.get('equipment_id')
        new_status = data.get('new_status')
        if equipment_id and new_status:
            self.state.update_equipment_status(
                equipment_id=equipment_id,
                new_status=new_status,
                task_id=data.get('current_task_id'),
            )

    def _handle_task_completed(self, event: Dict[str, Any]):
        """Task completed - update equipment back to IDLE"""
        data = event.get('data', {})
        equipment_id = data.get('equipment_id')
        if equipment_id:
            self.state.update_equipment_status(
                equipment_id=equipment_id,
                new_status='IDLE',
                task_id=None,
            )

    def _handle_storage_decided(self, event: Dict[str, Any]):
        """Storage location decided - update container destination"""
        data = event.get('data', {})
        container_id = data.get('container_id')
        selected_block = data.get('selected_block_id')

        if container_id and selected_block:
            container = self.state.get_container(container_id)
            if container:
                # Pre-reserve the slot in the block
                block = self.state.get_block(selected_block)
                if block:
                    logger.info(f"Storage pre-assigned: {container_id} → {selected_block}")
