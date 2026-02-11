"""
ATYard Event Schemas
Pydantic models for all 79 event types
"""

from datetime import datetime
from typing import Optional, Dict, Any, List
from uuid import UUID, uuid4
from pydantic import BaseModel, Field
from enum import Enum


# ============================================================
# EVENT CATEGORIES
# ============================================================

class EventCategory(str, Enum):
    """Event category enumeration"""
    INGESTION = "INGESTION"
    TWIN = "TWIN"
    ML = "ML"
    RULES = "RULES"
    DECISION = "DECISION"
    TASK = "TASK"
    EXECUTION = "EXECUTION"
    FEEDBACK = "FEEDBACK"
    EXCEPTION = "EXCEPTION"


class EventSource(str, Enum):
    """Event source enumeration"""
    GATE_SYSTEM = "GATE_SYSTEM"
    TOS = "TOS"
    EQUIPMENT_GPS = "EQUIPMENT_GPS"
    OPERATOR = "OPERATOR"
    ML_ENGINE = "ML_ENGINE"
    RULES_ENGINE = "RULES_ENGINE"
    DECISION_ENGINE = "DECISION_ENGINE"
    TASK_ORCHESTRATOR = "TASK_ORCHESTRATOR"
    DIGITAL_TWIN = "DIGITAL_TWIN"
    EQUIPMENT_DISPATCHER = "EQUIPMENT_DISPATCHER"
    FEEDBACK_ANALYZER = "FEEDBACK_ANALYZER"
    API = "API"


class EntityType(str, Enum):
    """Entity type enumeration"""
    CONTAINER = "CONTAINER"
    EQUIPMENT = "EQUIPMENT"
    BLOCK = "BLOCK"
    TASK = "TASK"
    PREDICTION = "PREDICTION"
    DECISION = "DECISION"
    RULE = "RULE"


# ============================================================
# BASE EVENT SCHEMA
# ============================================================

class BaseEvent(BaseModel):
    """Base event schema - all events inherit from this"""
    
    event_id: UUID = Field(default_factory=uuid4, description="Unique event identifier")
    event_type: str = Field(..., description="Type of event (e.g., GATE_CONTAINER_ARRIVED)")
    event_source: EventSource = Field(..., description="Source system that generated the event")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Event timestamp (UTC)")
    
    entity_type: Optional[EntityType] = Field(None, description="Type of entity affected")
    entity_id: Optional[str] = Field(None, description="ID of entity affected")
    
    correlation_id: Optional[UUID] = Field(None, description="ID to correlate related events")
    causation_id: Optional[UUID] = Field(None, description="ID of event that caused this event")
    
    version: str = Field(default="1.0", description="Event schema version")
    
    data: Dict[str, Any] = Field(default_factory=dict, description="Event-specific data")
    
    metadata: Dict[str, Any] = Field(
        default_factory=lambda: {
            "producer_service": None,
            "producer_version": None,
            "environment": None,
        },
        description="Additional metadata"
    )
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            UUID: lambda v: str(v)
        }


# ============================================================
# INGESTION EVENTS (1-12)
# ============================================================

class GateContainerArrivedEvent(BaseEvent):
    """Container arrived at gate"""
    event_type: str = "GATE_CONTAINER_ARRIVED"
    event_source: EventSource = EventSource.GATE_SYSTEM
    entity_type: EntityType = EntityType.CONTAINER


class GateTruckEnteredEvent(BaseEvent):
    """Truck entered terminal"""
    event_type: str = "GATE_TRUCK_ENTERED"
    event_source: EventSource = EventSource.GATE_SYSTEM


class GateTruckExitedEvent(BaseEvent):
    """Truck exited terminal"""
    event_type: str = "GATE_TRUCK_EXITED"
    event_source: EventSource = EventSource.GATE_SYSTEM


class VesselBerthArrivedEvent(BaseEvent):
    """Vessel arrived at berth"""
    event_type: str = "VESSEL_BERTH_ARRIVED"
    event_source: EventSource = EventSource.TOS


class VesselDischargeStartedEvent(BaseEvent):
    """Vessel discharge operations started"""
    event_type: str = "VESSEL_DISCHARGE_STARTED"
    event_source: EventSource = EventSource.TOS


class VesselLoadingStartedEvent(BaseEvent):
    """Vessel loading operations started"""
    event_type: str = "VESSEL_LOADING_STARTED"
    event_source: EventSource = EventSource.TOS


class EquipmentGPSUpdateEvent(BaseEvent):
    """Equipment GPS location update"""
    event_type: str = "EQUIPMENT_GPS_UPDATE"
    event_source: EventSource = EventSource.EQUIPMENT_GPS
    entity_type: EntityType = EntityType.EQUIPMENT


class EquipmentStatusChangedEvent(BaseEvent):
    """Equipment status changed (IDLE -> BUSY, etc.)"""
    event_type: str = "EQUIPMENT_STATUS_CHANGED"
    event_source: EventSource = EventSource.EQUIPMENT_GPS
    entity_type: EntityType = EntityType.EQUIPMENT


class OperatorShiftStartedEvent(BaseEvent):
    """Operator shift started"""
    event_type: str = "OPERATOR_SHIFT_STARTED"
    event_source: EventSource = EventSource.OPERATOR


class OperatorShiftEndedEvent(BaseEvent):
    """Operator shift ended"""
    event_type: str = "OPERATOR_SHIFT_ENDED"
    event_source: EventSource = EventSource.OPERATOR


class BookingReceivedEvent(BaseEvent):
    """Container booking received"""
    event_type: str = "BOOKING_RECEIVED"
    event_source: EventSource = EventSource.TOS
    entity_type: EntityType = EntityType.CONTAINER


class CustomsStatusUpdatedEvent(BaseEvent):
    """Customs status updated"""
    event_type: str = "CUSTOMS_STATUS_UPDATED"
    event_source: EventSource = EventSource.TOS
    entity_type: EntityType = EntityType.CONTAINER


# ============================================================
# DIGITAL TWIN EVENTS (13-19)
# ============================================================

class TwinContainerAddedEvent(BaseEvent):
    """Container added to digital twin"""
    event_type: str = "TWIN_CONTAINER_ADDED"
    event_source: EventSource = EventSource.DIGITAL_TWIN
    entity_type: EntityType = EntityType.CONTAINER


class TwinContainerMovedEvent(BaseEvent):
    """Container moved in digital twin"""
    event_type: str = "TWIN_CONTAINER_MOVED"
    event_source: EventSource = EventSource.DIGITAL_TWIN
    entity_type: EntityType = EntityType.CONTAINER


class TwinContainerRemovedEvent(BaseEvent):
    """Container removed from digital twin"""
    event_type: str = "TWIN_CONTAINER_REMOVED"
    event_source: EventSource = EventSource.DIGITAL_TWIN
    entity_type: EntityType = EntityType.CONTAINER


class TwinBlockOccupancyChangedEvent(BaseEvent):
    """Block occupancy changed in digital twin"""
    event_type: str = "TWIN_BLOCK_OCCUPANCY_CHANGED"
    event_source: EventSource = EventSource.DIGITAL_TWIN
    entity_type: EntityType = EntityType.BLOCK


class TwinEquipmentLocationUpdatedEvent(BaseEvent):
    """Equipment location updated in digital twin"""
    event_type: str = "TWIN_EQUIPMENT_LOCATION_UPDATED"
    event_source: EventSource = EventSource.DIGITAL_TWIN
    entity_type: EntityType = EntityType.EQUIPMENT


class TwinStateSyncedEvent(BaseEvent):
    """Digital twin state synced to database"""
    event_type: str = "TWIN_STATE_SYNCED"
    event_source: EventSource = EventSource.DIGITAL_TWIN


class TwinSnapshotCreatedEvent(BaseEvent):
    """Digital twin snapshot created"""
    event_type: str = "TWIN_SNAPSHOT_CREATED"
    event_source: EventSource = EventSource.DIGITAL_TWIN


# ============================================================
# ML PREDICTION EVENTS (20-26)
# ============================================================

class MLDwellTimePredictedEvent(BaseEvent):
    """Dwell time prediction made"""
    event_type: str = "ML_DWELL_TIME_PREDICTED"
    event_source: EventSource = EventSource.ML_ENGINE
    entity_type: EntityType = EntityType.PREDICTION


class MLMoveTimePredictedEvent(BaseEvent):
    """Move time prediction made"""
    event_type: str = "ML_MOVE_TIME_PREDICTED"
    event_source: EventSource = EventSource.ML_ENGINE
    entity_type: EntityType = EntityType.PREDICTION


class MLCongestionPredictedEvent(BaseEvent):
    """Congestion prediction made"""
    event_type: str = "ML_CONGESTION_PREDICTED"
    event_source: EventSource = EventSource.ML_ENGINE
    entity_type: EntityType = EntityType.PREDICTION


class MLDelayRiskPredictedEvent(BaseEvent):
    """Delay risk prediction made"""
    event_type: str = "ML_DELAY_RISK_PREDICTED"
    event_source: EventSource = EventSource.ML_ENGINE
    entity_type: EntityType = EntityType.PREDICTION


class MLEquipmentFailurePredictedEvent(BaseEvent):
    """Equipment failure prediction made"""
    event_type: str = "ML_EQUIPMENT_FAILURE_PREDICTED"
    event_source: EventSource = EventSource.ML_ENGINE
    entity_type: EntityType = EntityType.PREDICTION


class MLModelRetrainTriggeredEvent(BaseEvent):
    """Model retraining triggered"""
    event_type: str = "ML_MODEL_RETRAIN_TRIGGERED"
    event_source: EventSource = EventSource.ML_ENGINE


class MLModelRetrainCompletedEvent(BaseEvent):
    """Model retraining completed"""
    event_type: str = "ML_MODEL_RETRAIN_COMPLETED"
    event_source: EventSource = EventSource.ML_ENGINE


# ============================================================
# RULES ENGINE EVENTS (27-33)
# ============================================================

class RuleValidationStartedEvent(BaseEvent):
    """Rule validation started"""
    event_type: str = "RULE_VALIDATION_STARTED"
    event_source: EventSource = EventSource.RULES_ENGINE


class RuleValidationPassedEvent(BaseEvent):
    """Rule validation passed"""
    event_type: str = "RULE_VALIDATION_PASSED"
    event_source: EventSource = EventSource.RULES_ENGINE


class RuleValidationFailedEvent(BaseEvent):
    """Rule validation failed"""
    event_type: str = "RULE_VALIDATION_FAILED"
    event_source: EventSource = EventSource.RULES_ENGINE


class RuleViolationDetectedEvent(BaseEvent):
    """Rule violation detected"""
    event_type: str = "RULE_VIOLATION_DETECTED"
    event_source: EventSource = EventSource.RULES_ENGINE


class RuleOverrideRequestedEvent(BaseEvent):
    """Rule override requested"""
    event_type: str = "RULE_OVERRIDE_REQUESTED"
    event_source: EventSource = EventSource.RULES_ENGINE


class RuleOverrideApprovedEvent(BaseEvent):
    """Rule override approved"""
    event_type: str = "RULE_OVERRIDE_APPROVED"
    event_source: EventSource = EventSource.RULES_ENGINE


class RuleOverrideRejectedEvent(BaseEvent):
    """Rule override rejected"""
    event_type: str = "RULE_OVERRIDE_REJECTED"
    event_source: EventSource = EventSource.RULES_ENGINE


# ============================================================
# DECISION EVENTS (34-41)
# ============================================================

class DecisionRequestedEvent(BaseEvent):
    """Decision requested"""
    event_type: str = "DECISION_REQUESTED"
    event_source: EventSource = EventSource.DECISION_ENGINE


class DecisionStorageLocationScoredEvent(BaseEvent):
    """Storage location candidates scored"""
    event_type: str = "DECISION_STORAGE_LOCATION_SCORED"
    event_source: EventSource = EventSource.DECISION_ENGINE


class DecisionStorageLocationSelectedEvent(BaseEvent):
    """Storage location selected"""
    event_type: str = "DECISION_STORAGE_LOCATION_SELECTED"
    event_source: EventSource = EventSource.DECISION_ENGINE
    entity_type: EntityType = EntityType.DECISION


class DecisionEquipmentCandidatesEvaluatedEvent(BaseEvent):
    """Equipment candidates evaluated"""
    event_type: str = "DECISION_EQUIPMENT_CANDIDATES_EVALUATED"
    event_source: EventSource = EventSource.DECISION_ENGINE


class DecisionEquipmentSelectedEvent(BaseEvent):
    """Equipment selected"""
    event_type: str = "DECISION_EQUIPMENT_SELECTED"
    event_source: EventSource = EventSource.DECISION_ENGINE
    entity_type: EntityType = EntityType.DECISION


class DecisionPathCalculatedEvent(BaseEvent):
    """Path calculated"""
    event_type: str = "DECISION_PATH_CALCULATED"
    event_source: EventSource = EventSource.DECISION_ENGINE


class DecisionFinalizedEvent(BaseEvent):
    """Decision finalized"""
    event_type: str = "DECISION_FINALIZED"
    event_source: EventSource = EventSource.DECISION_ENGINE
    entity_type: EntityType = EntityType.DECISION


class DecisionRejectedEvent(BaseEvent):
    """Decision rejected"""
    event_type: str = "DECISION_REJECTED"
    event_source: EventSource = EventSource.DECISION_ENGINE


# ============================================================
# TASK LIFECYCLE EVENTS (42-53)
# ============================================================

class TaskCreatedEvent(BaseEvent):
    """Task created"""
    event_type: str = "TASK_CREATED"
    event_source: EventSource = EventSource.TASK_ORCHESTRATOR
    entity_type: EntityType = EntityType.TASK


class TaskValidatedEvent(BaseEvent):
    """Task validated"""
    event_type: str = "TASK_VALIDATED"
    event_source: EventSource = EventSource.TASK_ORCHESTRATOR
    entity_type: EntityType = EntityType.TASK


class TaskAssignedEvent(BaseEvent):
    """Task assigned to equipment"""
    event_type: str = "TASK_ASSIGNED"
    event_source: EventSource = EventSource.TASK_ORCHESTRATOR
    entity_type: EntityType = EntityType.TASK


class TaskQueuedEvent(BaseEvent):
    """Task queued"""
    event_type: str = "TASK_QUEUED"
    event_source: EventSource = EventSource.TASK_ORCHESTRATOR
    entity_type: EntityType = EntityType.TASK


class TaskStartedEvent(BaseEvent):
    """Task started"""
    event_type: str = "TASK_STARTED"
    event_source: EventSource = EventSource.TASK_ORCHESTRATOR
    entity_type: EntityType = EntityType.TASK


class TaskProgressUpdateEvent(BaseEvent):
    """Task progress update"""
    event_type: str = "TASK_PROGRESS_UPDATE"
    event_source: EventSource = EventSource.TASK_ORCHESTRATOR
    entity_type: EntityType = EntityType.TASK


class TaskPausedEvent(BaseEvent):
    """Task paused"""
    event_type: str = "TASK_PAUSED"
    event_source: EventSource = EventSource.TASK_ORCHESTRATOR
    entity_type: EntityType = EntityType.TASK


class TaskResumedEvent(BaseEvent):
    """Task resumed"""
    event_type: str = "TASK_RESUMED"
    event_source: EventSource = EventSource.TASK_ORCHESTRATOR
    entity_type: EntityType = EntityType.TASK


class TaskCompletedEvent(BaseEvent):
    """Task completed"""
    event_type: str = "TASK_COMPLETED"
    event_source: EventSource = EventSource.TASK_ORCHESTRATOR
    entity_type: EntityType = EntityType.TASK


class TaskFailedEvent(BaseEvent):
    """Task failed"""
    event_type: str = "TASK_FAILED"
    event_source: EventSource = EventSource.TASK_ORCHESTRATOR
    entity_type: EntityType = EntityType.TASK


class TaskCancelledEvent(BaseEvent):
    """Task cancelled"""
    event_type: str = "TASK_CANCELLED"
    event_source: EventSource = EventSource.TASK_ORCHESTRATOR
    entity_type: EntityType = EntityType.TASK


class TaskReassignedEvent(BaseEvent):
    """Task reassigned to different equipment"""
    event_type: str = "TASK_REASSIGNED"
    event_source: EventSource = EventSource.TASK_ORCHESTRATOR
    entity_type: EntityType = EntityType.TASK


# ============================================================
# EVENT TYPE REGISTRY
# ============================================================

# Map event type strings to their classes
EVENT_REGISTRY = {
    # Ingestion Events
    "GATE_CONTAINER_ARRIVED": GateContainerArrivedEvent,
    "GATE_TRUCK_ENTERED": GateTruckEnteredEvent,
    "GATE_TRUCK_EXITED": GateTruckExitedEvent,
    
    # Digital Twin Events
    "TWIN_CONTAINER_ADDED": TwinContainerAddedEvent,
    "TWIN_CONTAINER_MOVED": TwinContainerMovedEvent,
    "TWIN_CONTAINER_REMOVED": TwinContainerRemovedEvent,
    
    # ML Events
    "ML_DWELL_TIME_PREDICTED": MLDwellTimePredictedEvent,
    "ML_MOVE_TIME_PREDICTED": MLMoveTimePredictedEvent,
    
    # Task Events
    "TASK_CREATED": TaskCreatedEvent,
    "TASK_ASSIGNED": TaskAssignedEvent,
    "TASK_STARTED": TaskStartedEvent,
    "TASK_COMPLETED": TaskCompletedEvent,
    "TASK_FAILED": TaskFailedEvent,
    
    # Decision Events
    "DECISION_REQUESTED": DecisionRequestedEvent,
    "DECISION_FINALIZED": DecisionFinalizedEvent,
}
