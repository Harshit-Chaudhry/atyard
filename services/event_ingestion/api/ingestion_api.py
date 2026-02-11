"""
ATYard Event Ingestion API
FastAPI endpoints for receiving external events and publishing to Kafka
"""

from fastapi import FastAPI, HTTPException, status, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime
import logging

from services.event_ingestion.producers.gate_producer import GateEventProducer
from services.event_ingestion.producers.equipment_producer import EquipmentEventProducer
from config.settings import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="ATYard Event Ingestion API",
    description="API for ingesting container, equipment, and operational events",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize producers (singleton pattern)
gate_producer = GateEventProducer()
equipment_producer = EquipmentEventProducer()


# ============================================================
# REQUEST MODELS
# ============================================================

class ContainerArrivalRequest(BaseModel):
    """Request model for container arrival"""
    container_id: str = Field(..., description="Unique container number", example="MAEU123456")
    size: str = Field(..., description="Container size", example="40FT")
    type: str = Field(..., description="Container type", example="DRY")
    weight_kg: int = Field(..., description="Weight in kilograms", gt=0, le=45000)
    priority: int = Field(default=2, description="Priority (1=URGENT, 2=NORMAL, 3=LOW)", ge=1, le=3)
    destination_type: str = Field(..., description="Destination type", example="IMPORT")
    cargo_type: Optional[str] = Field(None, description="Type of cargo", example="ELECTRONICS")
    temperature_required: Optional[int] = Field(None, description="Required temperature (Celsius)")
    hazmat_class: Optional[str] = Field(None, description="Hazmat classification")
    vessel_name: Optional[str] = Field(None, description="Associated vessel name")
    truck_id: Optional[str] = Field(None, description="Truck identifier")
    booking_number: Optional[str] = Field(None, description="Booking reference")
    
    @validator('size')
    def validate_size(cls, v):
        allowed_sizes = ['20FT', '40FT', '45FT']
        if v not in allowed_sizes:
            raise ValueError(f"Size must be one of {allowed_sizes}")
        return v
    
    @validator('type')
    def validate_type(cls, v):
        allowed_types = ['DRY', 'REEFER', 'HAZMAT', 'OOG', 'TANK', 'FLAT_RACK']
        if v not in allowed_types:
            raise ValueError(f"Type must be one of {allowed_types}")
        return v
    
    @validator('destination_type')
    def validate_destination(cls, v):
        allowed = ['EXPORT', 'IMPORT', 'TRANSHIP', 'EMPTY']
        if v not in allowed:
            raise ValueError(f"Destination type must be one of {allowed}")
        return v


class EquipmentGPSUpdate(BaseModel):
    """Request model for equipment GPS update"""
    equipment_id: str = Field(..., description="Equipment identifier", example="RTG_01")
    latitude: float = Field(..., description="GPS latitude", ge=-90, le=90)
    longitude: float = Field(..., description="GPS longitude", ge=-180, le=180)
    speed_kmh: Optional[float] = Field(None, description="Speed in km/h", ge=0)
    heading: Optional[float] = Field(None, description="Direction in degrees", ge=0, lt=360)
    current_location: Optional[str] = Field(None, description="Block ID", example="BLOCK_A1")
    battery_level: Optional[int] = Field(None, description="Battery percentage", ge=0, le=100)
    fuel_level: Optional[int] = Field(None, description="Fuel percentage", ge=0, le=100)


class EquipmentStatusUpdate(BaseModel):
    """Request model for equipment status change"""
    equipment_id: str = Field(..., description="Equipment identifier", example="RTG_01")
    old_status: str = Field(..., description="Previous status")
    new_status: str = Field(..., description="New status")
    reason: Optional[str] = Field(None, description="Reason for change")
    current_task_id: Optional[int] = Field(None, description="Associated task ID")
    operator_id: Optional[str] = Field(None, description="Operator identifier")
    
    @validator('old_status', 'new_status')
    def validate_status(cls, v):
        allowed = ['IDLE', 'BUSY', 'CHARGING', 'MAINTENANCE', 'OFFLINE', 'BREAKDOWN']
        if v not in allowed:
            raise ValueError(f"Status must be one of {allowed}")
        return v


class TruckEntryRequest(BaseModel):
    """Request model for truck entry"""
    truck_id: str = Field(..., description="Truck identifier")
    driver_name: str = Field(..., description="Driver name")
    license_plate: str = Field(..., description="License plate number")
    containers: List[str] = Field(default=[], description="Container IDs on truck")


class TruckExitRequest(BaseModel):
    """Request model for truck exit"""
    truck_id: str = Field(..., description="Truck identifier")
    containers: List[str] = Field(default=[], description="Container IDs on truck")


# ============================================================
# RESPONSE MODELS
# ============================================================

class EventResponse(BaseModel):
    """Standard event response"""
    success: bool
    message: str
    event_id: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/", tags=["Health"])
async def root():
    """Root endpoint"""
    return {
        "service": "ATYard Event Ingestion API",
        "version": "1.0.0",
        "status": "running",
        "timestamp": datetime.utcnow().isoformat()
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "kafka_connected": True,  # TODO: Add actual Kafka health check
        "database_connected": True  # TODO: Add actual DB health check
    }


# ============================================================
# CONTAINER EVENTS
# ============================================================

@app.post(
    "/api/v1/events/gate/container-arrival",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Gate Events"]
)
async def container_arrival(request: ContainerArrivalRequest):
    """
    Publish container arrival event
    
    This endpoint is called when a container arrives at the gate.
    It validates the data and publishes an event to Kafka.
    """
    try:
        logger.info(f"Received container arrival: {request.container_id}")
        
        # Publish event
        success = gate_producer.publish_container_arrival(
            container_id=request.container_id,
            size=request.size,
            container_type=request.type,
            weight_kg=request.weight_kg,
            priority=request.priority,
            destination_type=request.destination_type,
            cargo_type=request.cargo_type,
            temperature_required=request.temperature_required,
            hazmat_class=request.hazmat_class,
            vessel_name=request.vessel_name,
            truck_id=request.truck_id,
            booking_number=request.booking_number
        )
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to publish event to Kafka"
            )
        
        return EventResponse(
            success=True,
            message=f"Container arrival event published successfully",
            event_id=request.container_id
        )
        
    except Exception as e:
        logger.error(f"Error processing container arrival: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.post(
    "/api/v1/events/gate/truck-entry",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Gate Events"]
)
async def truck_entry(request: TruckEntryRequest):
    """Publish truck entry event"""
    try:
        logger.info(f"Received truck entry: {request.truck_id}")
        
        success = gate_producer.publish_truck_entry(
            truck_id=request.truck_id,
            driver_name=request.driver_name,
            license_plate=request.license_plate,
            containers=request.containers
        )
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to publish event"
            )
        
        return EventResponse(
            success=True,
            message="Truck entry event published successfully",
            event_id=request.truck_id
        )
        
    except Exception as e:
        logger.error(f"Error processing truck entry: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.post(
    "/api/v1/events/gate/truck-exit",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Gate Events"]
)
async def truck_exit(request: TruckExitRequest):
    """Publish truck exit event"""
    try:
        logger.info(f"Received truck exit: {request.truck_id}")
        
        success = gate_producer.publish_truck_exit(
            truck_id=request.truck_id,
            containers=request.containers
        )
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to publish event"
            )
        
        return EventResponse(
            success=True,
            message="Truck exit event published successfully",
            event_id=request.truck_id
        )
        
    except Exception as e:
        logger.error(f"Error processing truck exit: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# ============================================================
# EQUIPMENT EVENTS
# ============================================================

@app.post(
    "/api/v1/events/equipment/gps-update",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Equipment Events"]
)
async def equipment_gps_update(request: EquipmentGPSUpdate):
    """Publish equipment GPS location update"""
    try:
        logger.debug(f"Received GPS update: {request.equipment_id}")
        
        success = equipment_producer.publish_gps_update(
            equipment_id=request.equipment_id,
            latitude=request.latitude,
            longitude=request.longitude,
            speed_kmh=request.speed_kmh,
            heading=request.heading,
            current_location=request.current_location,
            battery_level=request.battery_level,
            fuel_level=request.fuel_level
        )
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to publish event"
            )
        
        return EventResponse(
            success=True,
            message="GPS update published successfully",
            event_id=request.equipment_id
        )
        
    except Exception as e:
        logger.error(f"Error processing GPS update: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.post(
    "/api/v1/events/equipment/status-change",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Equipment Events"]
)
async def equipment_status_change(request: EquipmentStatusUpdate):
    """Publish equipment status change event"""
    try:
        logger.info(
            f"Received status change: {request.equipment_id} "
            f"({request.old_status} → {request.new_status})"
        )
        
        success = equipment_producer.publish_status_change(
            equipment_id=request.equipment_id,
            old_status=request.old_status,
            new_status=request.new_status,
            reason=request.reason,
            current_task_id=request.current_task_id,
            operator_id=request.operator_id
        )
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to publish event"
            )
        
        return EventResponse(
            success=True,
            message="Status change published successfully",
            event_id=request.equipment_id
        )
        
    except Exception as e:
        logger.error(f"Error processing status change: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# ============================================================
# SHUTDOWN HANDLER
# ============================================================

@app.on_event("shutdown")
async def shutdown_event():
    """Clean up resources on shutdown"""
    logger.info("Shutting down Event Ingestion API...")
    gate_producer.close()
    equipment_producer.close()
    logger.info("Producers closed successfully")


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "ingestion_api:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.app_debug,
        log_level=settings.log_level.lower()
    )
