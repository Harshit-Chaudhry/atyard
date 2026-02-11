"""
ATYard Digital Twin - Query API
FastAPI endpoints to query the live yard state in < 10ms
"""

import logging
from datetime import datetime
from typing import Optional, List
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from services.digital_twin.twin_state import YardState
from services.digital_twin.state_loader import StateLoader
from services.digital_twin.twin_consumer import TwinEventConsumer
from config.settings import settings

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────
# Create FastAPI app
# ─────────────────────────────────────────
app = FastAPI(
    title="ATYard Digital Twin API",
    description="Real-time yard state queries - all responses < 10ms",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state (loaded once on startup)
yard_state = YardState()
consumer = None


# ─────────────────────────────────────────
# STARTUP / SHUTDOWN
# ─────────────────────────────────────────

@app.on_event("startup")
async def startup():
    """Load state from DB and start Kafka consumer on startup"""
    global consumer

    logger.info("Digital Twin API starting up...")

    # 1. Load initial state from PostgreSQL
    loader = StateLoader(settings.database_url)
    success = loader.load_all(yard_state)

    if success:
        logger.info("Initial state loaded from database")
    else:
        logger.warning("Could not load from DB - starting with empty state")

    # 2. Start Kafka consumer to keep state fresh
    consumer = TwinEventConsumer(yard_state)
    consumer.start()

    logger.info("Digital Twin API ready!")


@app.on_event("shutdown")
async def shutdown():
    """Stop consumer on shutdown"""
    if consumer:
        consumer.stop()
    logger.info("Digital Twin API shut down")


# ─────────────────────────────────────────
# HEALTH
# ─────────────────────────────────────────

@app.get("/health", tags=["Health"])
async def health():
    return {
        "status": "healthy",
        "initialized": yard_state.initialized,
        "containers": len(yard_state.containers),
        "blocks": len(yard_state.blocks),
        "equipment": len(yard_state.equipment),
        "last_updated": yard_state.last_updated.isoformat(),
        "events_processed": yard_state.event_count,
    }


# ─────────────────────────────────────────
# YARD OVERVIEW
# ─────────────────────────────────────────

@app.get("/api/v1/yard/status", tags=["Yard"])
async def yard_status():
    """
    Complete yard overview - utilization, counts, equipment status.
    This is your dashboard endpoint.
    """
    return yard_state.get_yard_summary()


@app.get("/api/v1/yard/blocks", tags=["Yard"])
async def get_all_blocks(zone: Optional[str] = None, available_only: bool = False):
    """
    List all yard blocks with occupancy.
    Filter by zone or show only available blocks.
    """
    blocks = list(yard_state.blocks.values())

    if zone:
        blocks = [b for b in blocks if b.zone.upper() == zone.upper()]

    if available_only:
        blocks = [b for b in blocks if b.is_available]

    return {
        "total": len(blocks),
        "blocks": [
            {
                "block_id": b.block_id,
                "zone": b.zone,
                "total_slots": b.total_slots,
                "occupied": b.current_occupancy,
                "available": b.available_slots,
                "utilization_pct": b.utilization_pct,
                "status": b.status,
                "allows_reefer": b.allows_reefer,
                "allows_hazmat": b.allows_hazmat,
                "has_power_supply": b.has_power_supply,
                "distance_from_gate_m": b.distance_from_gate_m,
                "distance_from_quay_m": b.distance_from_quay_m,
            }
            for b in sorted(blocks, key=lambda x: x.block_id)
        ]
    }


# ─────────────────────────────────────────
# CONTAINERS
# ─────────────────────────────────────────

@app.get("/api/v1/containers/{container_id}", tags=["Containers"])
async def get_container(container_id: str):
    """Get the live state of a single container"""
    container = yard_state.get_container(container_id.upper())

    if not container:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Container {container_id} not found in yard"
        )

    return {
        "container_id": container.container_id,
        "size": container.size,
        "type": container.type,
        "weight_kg": container.weight_kg,
        "priority": container.priority,
        "status": container.status,
        "destination_type": container.destination_type,
        "current_location": container.current_location,
        "current_position": container.current_position,
        "arrival_timestamp": container.arrival_timestamp.isoformat(),
        "dwell_time_predicted_hrs": container.dwell_time_predicted_hrs,
        "cargo_type": container.cargo_type,
        "temperature_required": container.temperature_required,
        "hazmat_class": container.hazmat_class,
        "vessel_name": container.vessel_name,
        "truck_id": container.truck_id,
        "last_updated": container.updated_at.isoformat(),
    }


@app.get("/api/v1/containers", tags=["Containers"])
async def list_containers(
    status: Optional[str] = None,
    location: Optional[str] = None,
    type: Optional[str] = None,
    limit: int = 50
):
    """
    List containers with optional filters.
    Examples:
    - /api/v1/containers?status=ARRIVED
    - /api/v1/containers?location=BLOCK_A1
    - /api/v1/containers?type=REEFER
    """
    containers = list(yard_state.containers.values())

    if status:
        containers = [c for c in containers if c.status == status.upper()]
    if location:
        containers = [c for c in containers if c.current_location == location.upper()]
    if type:
        containers = [c for c in containers if c.type == type.upper()]

    # Sort by arrival time, newest first
    containers = sorted(containers, key=lambda c: c.arrival_timestamp, reverse=True)
    containers = containers[:limit]

    return {
        "total": len(yard_state.containers),
        "returned": len(containers),
        "containers": [
            {
                "container_id": c.container_id,
                "size": c.size,
                "type": c.type,
                "weight_kg": c.weight_kg,
                "priority": c.priority,
                "status": c.status,
                "location": c.current_location,
                "arrival_timestamp": c.arrival_timestamp.isoformat(),
            }
            for c in containers
        ]
    }


# ─────────────────────────────────────────
# BLOCKS
# ─────────────────────────────────────────

@app.get("/api/v1/blocks/{block_id}", tags=["Blocks"])
async def get_block(block_id: str):
    """Get detailed state of a single block including its containers"""
    block = yard_state.get_block(block_id.upper())

    if not block:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Block {block_id} not found"
        )

    containers_in_block = yard_state.get_containers_in_block(block_id.upper())

    return {
        "block_id": block.block_id,
        "zone": block.zone,
        "total_slots": block.total_slots,
        "occupied": block.current_occupancy,
        "available": block.available_slots,
        "utilization_pct": block.utilization_pct,
        "status": block.status,
        "allows_reefer": block.allows_reefer,
        "allows_hazmat": block.allows_hazmat,
        "has_power_supply": block.has_power_supply,
        "distance_from_gate_m": block.distance_from_gate_m,
        "distance_from_quay_m": block.distance_from_quay_m,
        "containers": [
            {
                "container_id": c.container_id,
                "type": c.type,
                "size": c.size,
                "weight_kg": c.weight_kg,
                "status": c.status,
                "position": c.current_position,
            }
            for c in containers_in_block
        ]
    }


@app.get("/api/v1/blocks/{block_id}/available", tags=["Blocks"])
async def check_block_available(block_id: str):
    """Quick check if a block has space available"""
    block = yard_state.get_block(block_id.upper())
    if not block:
        raise HTTPException(status_code=404, detail=f"Block {block_id} not found")

    return {
        "block_id": block.block_id,
        "is_available": block.is_available,
        "available_slots": block.available_slots,
        "utilization_pct": block.utilization_pct,
    }


# ─────────────────────────────────────────
# EQUIPMENT
# ─────────────────────────────────────────

@app.get("/api/v1/equipment", tags=["Equipment"])
async def list_equipment(
    status: Optional[str] = None,
    type: Optional[str] = None,
    idle_only: bool = False
):
    """List all equipment with current status"""
    equipment = list(yard_state.equipment.values())

    if status:
        equipment = [e for e in equipment if e.status == status.upper()]
    if type:
        equipment = [e for e in equipment if e.type == type.upper()]
    if idle_only:
        equipment = [e for e in equipment if e.is_available]

    return {
        "total": len(yard_state.equipment),
        "returned": len(equipment),
        "equipment": [
            {
                "equipment_id": e.equipment_id,
                "type": e.type,
                "status": e.status,
                "location": e.current_location,
                "power_level": e.power_level,
                "is_available": e.is_available,
                "current_task_id": e.current_task_id,
                "operator_id": e.operator_id,
                "last_updated": e.updated_at.isoformat(),
            }
            for e in sorted(equipment, key=lambda x: x.equipment_id)
        ]
    }


@app.get("/api/v1/equipment/{equipment_id}", tags=["Equipment"])
async def get_equipment(equipment_id: str):
    """Get detailed state of a single piece of equipment"""
    equip = yard_state.get_equipment(equipment_id.upper())

    if not equip:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Equipment {equipment_id} not found"
        )

    return {
        "equipment_id": equip.equipment_id,
        "type": equip.type,
        "status": equip.status,
        "current_location": equip.current_location,
        "latitude": equip.latitude,
        "longitude": equip.longitude,
        "speed_kmh": equip.speed_kmh,
        "max_weight_capacity_kg": equip.max_weight_capacity_kg,
        "max_height_tiers": equip.max_height_tiers,
        "battery_level_pct": equip.battery_level_pct,
        "fuel_level_pct": equip.fuel_level_pct,
        "is_available": equip.is_available,
        "is_low_power": equip.is_low_power,
        "current_task_id": equip.current_task_id,
        "operator_id": equip.operator_id,
        "last_updated": equip.updated_at.isoformat(),
    }


@app.get("/api/v1/equipment/idle/list", tags=["Equipment"])
async def get_idle_equipment(type: Optional[str] = None):
    """Get all idle/available equipment - used by decision engine"""
    idle = yard_state.get_idle_equipment(equipment_type=type)

    return {
        "count": len(idle),
        "equipment": [
            {
                "equipment_id": e.equipment_id,
                "type": e.type,
                "location": e.current_location,
                "power_level": e.power_level,
                "max_weight_kg": e.max_weight_capacity_kg,
            }
            for e in idle
        ]
    }


@app.get("/api/v1/blocks/available/list", tags=["Blocks"])
async def get_available_blocks_list(container_type: Optional[str] = None):
    """Get all available blocks - used by decision engine"""
    available = yard_state.get_available_blocks(container_type=container_type)

    return {
        "count": len(available),
        "blocks": [
            {
                "block_id": b.block_id,
                "zone": b.zone,
                "available_slots": b.available_slots,
                "utilization_pct": b.utilization_pct,
                "distance_from_gate_m": b.distance_from_gate_m,
                "distance_from_quay_m": b.distance_from_quay_m,
            }
            for b in sorted(available, key=lambda x: x.utilization_pct)
        ]
    }


# ─────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    uvicorn.run(
        "twin_api:app",
        host=settings.api_host,
        port=8001,              # Digital Twin runs on 8001
        reload=False,           # No reload (state would reset!)
        log_level="info"
    )
