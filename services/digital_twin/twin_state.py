"""
ATYard Digital Twin - Yard State Manager
Real-time in-memory representation of the entire yard
Answers ANY state query in < 10ms
"""

import logging
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)


# ============================================================
# DATA CLASSES - Pure Python objects for speed
# ============================================================

@dataclass
class ContainerState:
    """Live state of a single container"""
    container_id: str
    size: str
    type: str
    weight_kg: int
    priority: int
    status: str                         # ARRIVED, STORED, RETRIEVED, DEPARTED
    destination_type: str
    current_location: str               # GATE / BLOCK_A1 / VESSEL
    current_position: Optional[str]     # R05-B03-T2
    arrival_timestamp: datetime
    expected_departure: Optional[datetime] = None
    dwell_time_predicted_hrs: Optional[float] = None
    cargo_type: Optional[str] = None
    temperature_required: Optional[int] = None
    hazmat_class: Optional[str] = None
    vessel_name: Optional[str] = None
    truck_id: Optional[str] = None
    booking_number: Optional[str] = None
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class BlockState:
    """Live state of a yard block"""
    block_id: str
    zone: str
    total_slots: int
    current_occupancy: int
    allows_reefer: bool
    allows_hazmat: bool
    has_power_supply: bool
    allows_oog: bool
    max_weight_per_slot: int
    distance_from_gate_m: int
    distance_from_quay_m: int
    status: str                         # ACTIVE, MAINTENANCE, CLOSED
    containers: List[str] = field(default_factory=list)  # Container IDs
    updated_at: datetime = field(default_factory=datetime.utcnow)

    @property
    def available_slots(self) -> int:
        return self.total_slots - self.current_occupancy

    @property
    def utilization_pct(self) -> float:
        if self.total_slots == 0:
            return 0.0
        return round((self.current_occupancy / self.total_slots) * 100, 2)

    @property
    def is_full(self) -> bool:
        return self.current_occupancy >= self.total_slots

    @property
    def is_available(self) -> bool:
        return self.status == 'ACTIVE' and not self.is_full


@dataclass
class EquipmentState:
    """Live state of a piece of equipment"""
    equipment_id: str
    type: str
    status: str                         # IDLE, BUSY, CHARGING, MAINTENANCE, OFFLINE
    current_location: Optional[str]     # Block ID
    max_weight_capacity_kg: int
    max_height_tiers: int
    battery_level_pct: Optional[int]
    fuel_level_pct: Optional[int]
    current_task_id: Optional[int] = None
    operator_id: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    speed_kmh: Optional[float] = None
    updated_at: datetime = field(default_factory=datetime.utcnow)

    @property
    def is_available(self) -> bool:
        return self.status == 'IDLE'

    @property
    def power_level(self) -> Optional[int]:
        """Return battery or fuel level (whichever applies)"""
        return self.battery_level_pct or self.fuel_level_pct

    @property
    def is_low_power(self) -> bool:
        level = self.power_level
        return level is not None and level < 20

    def can_handle(self, weight_kg: int) -> bool:
        return weight_kg <= self.max_weight_capacity_kg


# ============================================================
# YARD STATE - The Single Source of Truth
# ============================================================

class YardState:
    """
    Complete in-memory state of the entire yard.

    This is the Digital Twin - it mirrors reality and answers
    every question about the yard in microseconds.

    Structure:
        containers: {container_id -> ContainerState}
        blocks:     {block_id     -> BlockState}
        equipment:  {equip_id     -> EquipmentState}
    """

    def __init__(self):
        # Core state dictionaries
        self.containers: Dict[str, ContainerState] = {}
        self.blocks: Dict[str, BlockState] = {}
        self.equipment: Dict[str, EquipmentState] = {}

        # Metadata
        self.last_updated: datetime = datetime.utcnow()
        self.event_count: int = 0
        self.initialized: bool = False

        logger.info("YardState initialized (empty)")

    # ─────────────────────────────────────────
    # CONTAINER OPERATIONS
    # ─────────────────────────────────────────

    def add_container(self, container: ContainerState):
        """Add a new container to the yard"""
        self.containers[container.container_id] = container
        self._touch()
        logger.info(f"Container added: {container.container_id} at {container.current_location}")

    def move_container(self, container_id: str, new_location: str, new_position: Optional[str] = None):
        """Move container to a new location"""
        if container_id not in self.containers:
            logger.warning(f"Move failed - container not found: {container_id}")
            return False

        container = self.containers[container_id]
        old_location = container.current_location

        # Remove from old block
        if old_location and old_location in self.blocks:
            block = self.blocks[old_location]
            if container_id in block.containers:
                block.containers.remove(container_id)
                block.current_occupancy = max(0, block.current_occupancy - 1)
                block.updated_at = datetime.utcnow()

        # Add to new block
        if new_location in self.blocks:
            block = self.blocks[new_location]
            if container_id not in block.containers:
                block.containers.append(container_id)
                block.current_occupancy += 1
                block.updated_at = datetime.utcnow()

        # Update container
        container.current_location = new_location
        container.current_position = new_position
        container.status = 'STORED'
        container.updated_at = datetime.utcnow()

        self._touch()
        logger.info(f"Container moved: {container_id}  {old_location} → {new_location}")
        return True

    def remove_container(self, container_id: str):
        """Remove container from yard (departed)"""
        if container_id not in self.containers:
            return False

        container = self.containers[container_id]

        # Remove from block
        if container.current_location in self.blocks:
            block = self.blocks[container.current_location]
            if container_id in block.containers:
                block.containers.remove(container_id)
                block.current_occupancy = max(0, block.current_occupancy - 1)
                block.updated_at = datetime.utcnow()

        # Mark as departed
        container.status = 'DEPARTED'
        container.actual_departure = datetime.utcnow()
        container.updated_at = datetime.utcnow()

        # Remove from active containers
        del self.containers[container_id]

        self._touch()
        logger.info(f"Container removed from yard: {container_id}")
        return True

    # ─────────────────────────────────────────
    # EQUIPMENT OPERATIONS
    # ─────────────────────────────────────────

    def update_equipment_location(
        self,
        equipment_id: str,
        location: Optional[str] = None,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        speed_kmh: Optional[float] = None
    ):
        """Update equipment GPS and location"""
        if equipment_id not in self.equipment:
            logger.warning(f"Equipment not found: {equipment_id}")
            return False

        equip = self.equipment[equipment_id]
        if location:
            equip.current_location = location
        if latitude is not None:
            equip.latitude = latitude
        if longitude is not None:
            equip.longitude = longitude
        if speed_kmh is not None:
            equip.speed_kmh = speed_kmh
        equip.updated_at = datetime.utcnow()

        self._touch()
        return True

    def update_equipment_status(self, equipment_id: str, new_status: str, task_id: Optional[int] = None):
        """Update equipment status"""
        if equipment_id not in self.equipment:
            logger.warning(f"Equipment not found: {equipment_id}")
            return False

        equip = self.equipment[equipment_id]
        old_status = equip.status
        equip.status = new_status
        if task_id is not None:
            equip.current_task_id = task_id
        equip.updated_at = datetime.utcnow()

        self._touch()
        logger.info(f"Equipment status: {equipment_id}  {old_status} → {new_status}")
        return True

    def update_equipment_power(self, equipment_id: str, battery: Optional[int] = None, fuel: Optional[int] = None):
        """Update equipment battery/fuel level"""
        if equipment_id not in self.equipment:
            return False

        equip = self.equipment[equipment_id]
        if battery is not None:
            equip.battery_level_pct = battery
        if fuel is not None:
            equip.fuel_level_pct = fuel
        equip.updated_at = datetime.utcnow()

        self._touch()
        return True

    # ─────────────────────────────────────────
    # QUERY OPERATIONS  ← The fast ones!
    # ─────────────────────────────────────────

    def get_container(self, container_id: str) -> Optional[ContainerState]:
        """Get single container state"""
        return self.containers.get(container_id)

    def get_block(self, block_id: str) -> Optional[BlockState]:
        """Get single block state"""
        return self.blocks.get(block_id)

    def get_equipment(self, equipment_id: str) -> Optional[EquipmentState]:
        """Get single equipment state"""
        return self.equipment.get(equipment_id)

    def get_available_blocks(self, container_type: str = None) -> List[BlockState]:
        """Get all blocks that have space available"""
        available = [b for b in self.blocks.values() if b.is_available]

        if container_type == 'REEFER':
            available = [b for b in available if b.allows_reefer and b.has_power_supply]
        elif container_type == 'HAZMAT':
            available = [b for b in available if b.allows_hazmat]
        elif container_type == 'OOG':
            available = [b for b in available if b.allows_oog]

        return available

    def get_idle_equipment(self, equipment_type: str = None) -> List[EquipmentState]:
        """Get all idle/available equipment"""
        idle = [e for e in self.equipment.values() if e.is_available and not e.is_low_power]

        if equipment_type:
            idle = [e for e in idle if e.type == equipment_type]

        return idle

    def get_blocks_by_zone(self, zone: str) -> List[BlockState]:
        """Get all blocks in a zone"""
        return [b for b in self.blocks.values() if b.zone == zone]

    def get_containers_in_block(self, block_id: str) -> List[ContainerState]:
        """Get all containers in a block"""
        block = self.blocks.get(block_id)
        if not block:
            return []
        return [self.containers[cid] for cid in block.containers if cid in self.containers]

    # ─────────────────────────────────────────
    # SUMMARY STATS
    # ─────────────────────────────────────────

    def get_yard_summary(self) -> Dict[str, Any]:
        """Get complete yard summary in one call"""
        total_slots = sum(b.total_slots for b in self.blocks.values())
        total_occupied = sum(b.current_occupancy for b in self.blocks.values())

        equip_by_status = {}
        for e in self.equipment.values():
            equip_by_status[e.status] = equip_by_status.get(e.status, 0) + 1

        blocks_utilization = {
            b.block_id: b.utilization_pct
            for b in self.blocks.values()
        }

        return {
            "timestamp": datetime.utcnow().isoformat(),
            "containers": {
                "total_active": len(self.containers),
                "by_type": self._count_containers_by('type'),
                "by_status": self._count_containers_by('status'),
                "by_destination": self._count_containers_by('destination_type'),
            },
            "blocks": {
                "total": len(self.blocks),
                "total_slots": total_slots,
                "occupied_slots": total_occupied,
                "overall_utilization_pct": round((total_occupied / total_slots * 100), 2) if total_slots else 0,
                "utilization_by_block": blocks_utilization,
                "full_blocks": sum(1 for b in self.blocks.values() if b.is_full),
                "available_blocks": sum(1 for b in self.blocks.values() if b.is_available),
            },
            "equipment": {
                "total": len(self.equipment),
                "by_status": equip_by_status,
                "idle_count": equip_by_status.get('IDLE', 0),
                "busy_count": equip_by_status.get('BUSY', 0),
            },
            "system": {
                "last_updated": self.last_updated.isoformat(),
                "total_events_processed": self.event_count,
                "initialized": self.initialized,
            }
        }

    def _count_containers_by(self, field: str) -> Dict[str, int]:
        counts = {}
        for c in self.containers.values():
            val = getattr(c, field, 'UNKNOWN')
            counts[val] = counts.get(val, 0) + 1
        return counts

    def _touch(self):
        """Update the last_updated timestamp"""
        self.last_updated = datetime.utcnow()
        self.event_count += 1
