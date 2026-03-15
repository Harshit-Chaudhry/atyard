"""
ATYard Digital Twin - State Loader
Loads initial yard state from PostgreSQL database into memory
"""

import logging
from datetime import datetime
from typing import Optional
import psycopg2
import psycopg2.extras

from services.digital_twin.twin_state import YardState, ContainerState, BlockState, EquipmentState

logger = logging.getLogger(__name__)


class StateLoader:
    """
    Loads the initial state from PostgreSQL into the Digital Twin.
    Called once on startup, then Kafka events keep state in sync.
    """

    def __init__(self, db_url: str):
        self.db_url = db_url

    def _get_connection(self):
        return psycopg2.connect(self.db_url)

    def load_all(self, state: YardState) -> bool:
        """
        Load all state (blocks, equipment, containers) from DB.
        Returns True if successful.
        """
        try:
            logger.info("Loading yard state from database...")
            conn = self._get_connection()

            self._load_blocks(conn, state)
            self._load_equipment(conn, state)
            self._load_containers(conn, state)

            conn.close()

            state.initialized = True
            logger.info(
                f"State loaded: "
                f"{len(state.blocks)} blocks, "
                f"{len(state.equipment)} equipment, "
                f"{len(state.containers)} containers"
            )
            return True

        except Exception as e:
            logger.error(f"Failed to load state from DB: {e}")
            return False

    def _load_blocks(self, conn, state: YardState):
        """Load all yard blocks"""
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute("""
                SELECT id, zone, total_slots, current_occupancy,
                       allows_reefer, allows_hazmat, allows_oog,
                       has_power_supply, max_weight_per_slot,
                       distance_from_gate_m, distance_from_quay_m, status
                FROM yard_blocks
                WHERE status != 'CLOSED'
                ORDER BY id
            """)
            rows = cur.fetchall()

        for row in rows:
            block = BlockState(
                block_id=row['id'],
                zone=row['zone'],
                total_slots=row['total_slots'],
                current_occupancy=row['current_occupancy'],
                allows_reefer=row['allows_reefer'],
                allows_hazmat=row['allows_hazmat'],
                allows_oog=row['allows_oog'],
                has_power_supply=row['has_power_supply'],
                max_weight_per_slot=row['max_weight_per_slot'],
                distance_from_gate_m=row['distance_from_gate_m'],
                distance_from_quay_m=row['distance_from_quay_m'],
                status=row['status'],
            )
            state.blocks[block.block_id] = block

        logger.info(f"Loaded {len(rows)} blocks")

    def _load_equipment(self, conn, state: YardState):
        """Load all equipment"""
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute("""
                SELECT id, type, status, current_location,
                       max_weight_capacity_kg, max_height_tiers,
                       battery_level_pct, fuel_level_pct,
                       current_task_id, operator_id
                FROM equipment
                WHERE status != 'OFFLINE'
                ORDER BY id
            """)
            rows = cur.fetchall()

        for row in rows:
            equip = EquipmentState(
                equipment_id=row['id'],
                type=row['type'],
                status=row['status'],
                current_location=row['current_location'],
                max_weight_capacity_kg=row['max_weight_capacity_kg'],
                max_height_tiers=row['max_height_tiers'],
                battery_level_pct=row['battery_level_pct'],
                fuel_level_pct=row['fuel_level_pct'],
                current_task_id=row['current_task_id'],
                operator_id=row['operator_id'],
            )
            state.equipment[equip.equipment_id] = equip

        logger.info(f"Loaded {len(rows)} equipment")

    def _load_containers(self, conn, state: YardState):
        """Load all active containers"""
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute("""
                SELECT id, size, type, weight_kg, priority,
                       status, destination_type, current_location,
                       current_position, arrival_timestamp,
                       expected_departure, dwell_time_predicted_hrs,
                       cargo_type, temperature_required, hazmat_class,
                       vessel_name, truck_id, booking_number
                FROM containers
                WHERE status NOT IN ('DEPARTED')
                ORDER BY arrival_timestamp DESC
            """)
            rows = cur.fetchall()

        for row in rows:
            container = ContainerState(
                container_id=row['id'],
                size=row['size'],
                type=row['type'],
                weight_kg=row['weight_kg'],
                priority=row['priority'],
                status=row['status'],
                destination_type=row['destination_type'],
                current_location=row['current_location'] or 'GATE',
                current_position=row['current_position'],
                arrival_timestamp=row['arrival_timestamp'],
                expected_departure=row['expected_departure'],
                dwell_time_predicted_hrs=row['dwell_time_predicted_hrs'],
                cargo_type=row['cargo_type'],
                temperature_required=row['temperature_required'],
                hazmat_class=row['hazmat_class'],
                vessel_name=row['vessel_name'],
                truck_id=row['truck_id'],
                booking_number=row['booking_number'],
            )
            state.containers[container.container_id] = container

            # Register container in its block
            if container.current_location and container.current_location in state.blocks:
                block = state.blocks[container.current_location]
                if container.container_id not in block.containers:
                    block.containers.append(container.container_id)

        logger.info(f"Loaded {len(rows)} active containers")
