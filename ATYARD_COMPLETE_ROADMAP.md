# 🎯 ATYard - Complete Implementation Roadmap
## AI-Powered Automated Terminal Yard Management System

**Version:** 1.0  
**Last Updated:** January 31, 2026  
**Status:** Ready for Implementation

---

## 📑 Table of Contents

1. [Executive Summary](#executive-summary)
2. [System Overview](#system-overview)
3. [Technology Stack](#technology-stack)
4. [Architecture Design](#architecture-design)
5. [Database Schema](#database-schema)
6. [Event Catalog](#event-catalog)
7. [Component Details](#component-details)
8. [Implementation Phases](#implementation-phases)
9. [Decision Logic](#decision-logic)
10. [Success Metrics](#success-metrics)
11. [Project Structure](#project-structure)
12. [Getting Started](#getting-started)

---

## 1. Executive Summary

### Problem Statement

**Before ATYard:**
- Manual decisions on container storage locations
- Random equipment assignment
- No prediction of container dwell times
- No learning from past operations
- Inefficient movements and high operational costs

**After ATYard:**
- Automatic optimal storage location selection
- Intelligent equipment assignment
- Predictive planning capabilities
- Continuous learning and improvement
- Minimized travel time and operational costs

### Core Value Proposition

ATYard is an event-driven, AI-powered yard management system that combines:
- **Real-time Digital Twin** for accurate yard state
- **Machine Learning** for predictive insights
- **Rules Engine** for business constraint enforcement
- **Decision Engine** for optimal choices
- **Feedback Loop** for continuous improvement

### Key Features

1. **Event-Sourced Architecture** - Complete audit trail and replayability
2. **Hybrid AI Decision Making** - Rules + ML for explainable optimization
3. **Real-time Processing** - Sub-second decision latency
4. **Self-Improving System** - Automatic model retraining
5. **Scalable Infrastructure** - Kafka-based event streaming

---

## 2. System Overview

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────┐
│                  INPUT LAYER                            │
│  (Gate Systems, Vessel Schedule, Equipment GPS, TOS)    │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│             EVENT INGESTION SERVICE                     │
│        (Normalize, Validate, Publish Events)            │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│                  KAFKA EVENT BUS                        │
│  Topics: container-events, equipment-events, task-      │
│          events, decision-events, ml-events, feedback   │
└────────────────────┬────────────────────────────────────┘
                     │
          ┌──────────┼──────────┐
          ▼          ▼          ▼
    ┌─────────┐ ┌────────┐ ┌─────────┐
    │Digital  │ │  ML    │ │ Rules   │
    │  Twin   │ │Service │ │ Engine  │
    └────┬────┘ └───┬────┘ └────┬────┘
         │          │           │
         └──────────┼───────────┘
                    ▼
          ┌──────────────────┐
          │ Decision Engine  │
          └────────┬─────────┘
                   ▼
          ┌──────────────────┐
          │Task Orchestrator │
          └────────┬─────────┘
                   ▼
          ┌──────────────────┐
          │Equipment         │
          │ Dispatcher       │
          └────────┬─────────┘
                   ▼
          ┌──────────────────┐
          │  Feedback Loop   │
          │  (ML Retraining) │
          └──────────────────┘
```

### Data Flow

```
External Event → Ingestion → Kafka → Digital Twin Update
                                   ↓
                         Rules Validation + ML Prediction
                                   ↓
                              Decision Making
                                   ↓
                              Task Creation
                                   ↓
                            Task Execution
                                   ↓
                          Feedback Collection
                                   ↓
                          Model Retraining
```

---

## 3. Technology Stack

### Backend Services
- **Python 3.11+** - Primary programming language
- **FastAPI** - API Gateway and REST endpoints
- **Kafka-Python** - Kafka client library
- **SQLAlchemy** - ORM for database operations
- **Psycopg2** - PostgreSQL driver
- **Pydantic** - Data validation and serialization
- **Scikit-learn** - Machine learning models
- **NumPy/Pandas** - Data processing

### Infrastructure
- **Apache Kafka** - Event streaming platform
- **Zookeeper** - Kafka coordination
- **PostgreSQL 15** - Relational database
- **Docker & Docker Compose** - Containerization
- **Redis** (Optional) - Caching for Digital Twin
- **Prometheus + Grafana** (Optional) - Monitoring

### Development Tools
- **Git** - Version control
- **pytest** - Testing framework
- **Black** - Code formatting
- **Flake8** - Linting
- **Postman** - API testing

---

## 4. Architecture Design

### Event-Driven Architecture Principles

1. **Event Sourcing**: All state changes captured as immutable events
2. **CQRS Pattern**: Separate read and write models
3. **Eventual Consistency**: Services converge to consistent state
4. **Idempotency**: All operations safe to retry
5. **Decoupling**: Services communicate only via events

### Kafka Topic Design

```yaml
Topics:
  container-events:
    partitions: 3
    replication_factor: 2
    retention_ms: 604800000  # 7 days
    
  equipment-events:
    partitions: 3
    replication_factor: 2
    retention_ms: 604800000
    
  task-events:
    partitions: 5
    replication_factor: 2
    retention_ms: 2592000000  # 30 days
    
  decision-events:
    partitions: 2
    replication_factor: 2
    retention_ms: 2592000000
    
  ml-events:
    partitions: 2
    replication_factor: 2
    retention_ms: 7776000000  # 90 days
    
  feedback-events:
    partitions: 2
    replication_factor: 2
    retention_ms: 15552000000  # 180 days
    
  exception-events:
    partitions: 1
    replication_factor: 2
    retention_ms: 7776000000
    
  twin-state-events:
    partitions: 2
    replication_factor: 2
    retention_ms: 604800000
```

### Event Schema Standard

```json
{
  "event_id": "uuid-v4",
  "event_type": "GATE_CONTAINER_ARRIVED",
  "event_source": "GATE_SYSTEM",
  "timestamp": "2026-01-31T10:30:00.000Z",
  "entity_type": "CONTAINER",
  "entity_id": "MAEU123456",
  "correlation_id": "uuid-v4",
  "causation_id": "uuid-v4",
  "version": "1.0",
  "data": {
    "size": "40FT",
    "type": "DRY",
    "weight_kg": 25000,
    "priority": 2,
    "destination_type": "EXPORT"
  },
  "metadata": {
    "producer_service": "event-ingestion",
    "producer_version": "1.0.0",
    "environment": "production"
  }
}
```

### Consumer Group Strategy

```yaml
Consumer Groups:
  digital-twin-group:
    topics: [container-events, equipment-events, task-events]
    instances: 2
    
  ml-prediction-group:
    topics: [container-events, decision-events]
    instances: 1
    
  rules-engine-group:
    topics: [decision-events]
    instances: 1
    
  decision-engine-group:
    topics: [ml-events, container-events]
    instances: 2
    
  task-orchestrator-group:
    topics: [decision-events, equipment-events]
    instances: 2
    
  feedback-analyzer-group:
    topics: [task-events, ml-events]
    instances: 1
```

---

## 5. Database Schema

### Core Tables

#### 5.1 containers

Complete record of all containers in the yard.

```sql
CREATE TABLE containers (
    id VARCHAR(20) PRIMARY KEY,  -- Container number (e.g., MAEU123456)
    size VARCHAR(10) NOT NULL,  -- 20FT, 40FT, 45FT
    type VARCHAR(20) NOT NULL,  -- DRY, REEFER, HAZMAT, OOG
    weight_kg INTEGER NOT NULL,
    priority INTEGER NOT NULL,  -- 1=URGENT, 2=NORMAL, 3=LOW
    cargo_type VARCHAR(50),
    temperature_required INTEGER,  -- For reefers
    hazmat_class VARCHAR(20),  -- CLASS_1, CLASS_3, etc.
    customs_status VARCHAR(20) DEFAULT 'PENDING',
    current_location VARCHAR(50),  -- Block ID or GATE or VESSEL
    current_position VARCHAR(20),  -- R12-B05-T3
    destination_type VARCHAR(20) NOT NULL,  -- EXPORT, IMPORT, TRANSHIP
    status VARCHAR(20) NOT NULL DEFAULT 'ARRIVED',
    arrival_timestamp TIMESTAMP NOT NULL DEFAULT NOW(),
    expected_departure TIMESTAMP,
    actual_departure TIMESTAMP,
    dwell_time_predicted_hrs DECIMAL(10,2),
    dwell_time_actual_hrs DECIMAL(10,2),
    vessel_name VARCHAR(100),
    truck_id VARCHAR(50),
    booking_number VARCHAR(50),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_containers_status ON containers(status);
CREATE INDEX idx_containers_location ON containers(current_location);
CREATE INDEX idx_containers_arrival ON containers(arrival_timestamp);
CREATE INDEX idx_containers_type ON containers(type);
```

#### 5.2 yard_blocks

Physical storage areas in the terminal yard.

```sql
CREATE TABLE yard_blocks (
    id VARCHAR(20) PRIMARY KEY,  -- BLOCK_A1, BLOCK_B2
    zone VARCHAR(20) NOT NULL,  -- IMPORT, EXPORT, REEFER, HAZMAT, EMPTY
    total_slots INTEGER NOT NULL,
    current_occupancy INTEGER NOT NULL DEFAULT 0,
    rows INTEGER NOT NULL,
    bays INTEGER NOT NULL,
    tiers INTEGER NOT NULL,
    allows_reefer BOOLEAN NOT NULL DEFAULT FALSE,
    allows_hazmat BOOLEAN NOT NULL DEFAULT FALSE,
    allows_oog BOOLEAN NOT NULL DEFAULT FALSE,
    has_power_supply BOOLEAN NOT NULL DEFAULT FALSE,
    max_weight_per_slot INTEGER NOT NULL,
    distance_from_gate_m INTEGER NOT NULL,
    distance_from_quay_m INTEGER NOT NULL,
    ground_type VARCHAR(20),  -- PAVED, GRAVEL
    lighting BOOLEAN NOT NULL DEFAULT TRUE,
    status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_blocks_zone ON yard_blocks(zone);
CREATE INDEX idx_blocks_status ON yard_blocks(status);
```

#### 5.3 equipment

Container Handling Equipment (CHE) inventory.

```sql
CREATE TABLE equipment (
    id VARCHAR(20) PRIMARY KEY,  -- RTG_01, RS_05
    type VARCHAR(30) NOT NULL,  -- RTG, REACH_STACKER, FORKLIFT, YARD_TRUCK
    status VARCHAR(20) NOT NULL DEFAULT 'IDLE',
    current_location VARCHAR(50),  -- Block ID
    current_position_gps POINT,  -- PostGIS geometry
    max_weight_capacity_kg INTEGER NOT NULL,
    max_height_tiers INTEGER NOT NULL,
    battery_level_pct INTEGER DEFAULT 100,
    fuel_level_pct INTEGER DEFAULT 100,
    last_maintenance_date DATE,
    next_maintenance_due DATE,
    current_task_id INTEGER,
    speed_kmh DECIMAL(5,2),
    operator_id VARCHAR(50),
    shift VARCHAR(20),  -- DAY, NIGHT
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_equipment_status ON equipment(status);
CREATE INDEX idx_equipment_type ON equipment(type);
CREATE INDEX idx_equipment_location ON equipment(current_location);
```

#### 5.4 tasks

All container movement work orders.

```sql
CREATE TABLE tasks (
    id SERIAL PRIMARY KEY,
    task_type VARCHAR(20) NOT NULL,  -- STORAGE, RETRIEVAL, RELOCATION, LOADING
    container_id VARCHAR(20) NOT NULL REFERENCES containers(id),
    equipment_id VARCHAR(20) REFERENCES equipment(id),
    from_location VARCHAR(50),
    from_position VARCHAR(20),
    to_location VARCHAR(50) NOT NULL,
    to_position VARCHAR(20),
    status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
    priority INTEGER NOT NULL,
    estimated_duration_min INTEGER,
    actual_duration_min INTEGER,
    estimated_distance_m INTEGER,
    actual_distance_m INTEGER,
    path_planned JSONB,  -- Array of waypoints
    path_actual JSONB,  -- GPS coordinates
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    assigned_at TIMESTAMP,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    failed_reason TEXT,
    assigned_by VARCHAR(50),
    CONSTRAINT fk_equipment FOREIGN KEY(equipment_id) REFERENCES equipment(id)
);

CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_container ON tasks(container_id);
CREATE INDEX idx_tasks_equipment ON tasks(equipment_id);
CREATE INDEX idx_tasks_created ON tasks(created_at);
```

#### 5.5 events

Complete audit trail of all system events.

```sql
CREATE TABLE events (
    id SERIAL PRIMARY KEY,
    event_id UUID NOT NULL UNIQUE,
    event_type VARCHAR(100) NOT NULL,
    event_source VARCHAR(50) NOT NULL,
    entity_type VARCHAR(50),
    entity_id VARCHAR(50),
    event_data JSONB NOT NULL,
    correlation_id UUID,
    causation_id UUID,
    version VARCHAR(10) DEFAULT '1.0',
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    processed_at TIMESTAMP,
    processor VARCHAR(50)
);

CREATE INDEX idx_events_type ON events(event_type);
CREATE INDEX idx_events_entity ON events(entity_type, entity_id);
CREATE INDEX idx_events_created ON events(created_at);
CREATE INDEX idx_events_correlation ON events(correlation_id);
```

#### 5.6 ml_predictions

ML prediction storage and tracking.

```sql
CREATE TABLE ml_predictions (
    id SERIAL PRIMARY KEY,
    prediction_type VARCHAR(50) NOT NULL,
    model_version VARCHAR(20) NOT NULL,
    container_id VARCHAR(20) REFERENCES containers(id),
    task_id INTEGER REFERENCES tasks(id),
    features_used JSONB NOT NULL,
    predicted_value DECIMAL(10,2) NOT NULL,
    actual_value DECIMAL(10,2),
    accuracy_score DECIMAL(5,2),
    confidence_score DECIMAL(5,2),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_predictions_type ON ml_predictions(prediction_type);
CREATE INDEX idx_predictions_container ON ml_predictions(container_id);
CREATE INDEX idx_predictions_created ON ml_predictions(created_at);
```

#### 5.7 rules_violations

Business rules violation tracking.

```sql
CREATE TABLE rules_violations (
    id SERIAL PRIMARY KEY,
    rule_name VARCHAR(100) NOT NULL,
    severity VARCHAR(20) NOT NULL,  -- CRITICAL, WARNING, INFO
    entity_type VARCHAR(50) NOT NULL,
    entity_id VARCHAR(50) NOT NULL,
    violation_details JSONB NOT NULL,
    overridden BOOLEAN DEFAULT FALSE,
    override_reason TEXT,
    override_by VARCHAR(50),
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_violations_severity ON rules_violations(severity);
CREATE INDEX idx_violations_entity ON rules_violations(entity_type, entity_id);
```

#### 5.8 feedback_loop

Learning dataset for ML model improvement.

```sql
CREATE TABLE feedback_loop (
    id SERIAL PRIMARY KEY,
    container_id VARCHAR(20) NOT NULL REFERENCES containers(id),
    task_id INTEGER REFERENCES tasks(id),
    feature_snapshot JSONB NOT NULL,
    dwell_predicted DECIMAL(10,2),
    dwell_actual DECIMAL(10,2),
    move_time_predicted INTEGER,
    move_time_actual INTEGER,
    storage_decision_score DECIMAL(5,2),
    equipment_decision_score DECIMAL(5,2),
    used_for_training BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_feedback_container ON feedback_loop(container_id);
CREATE INDEX idx_feedback_training ON feedback_loop(used_for_training);
```

#### 5.9 yard_snapshots

Periodic full yard state captures.

```sql
CREATE TABLE yard_snapshots (
    id SERIAL PRIMARY KEY,
    snapshot_time TIMESTAMP NOT NULL,
    total_containers INTEGER NOT NULL,
    total_tasks_pending INTEGER NOT NULL,
    total_tasks_in_progress INTEGER NOT NULL,
    equipment_idle INTEGER NOT NULL,
    equipment_busy INTEGER NOT NULL,
    blocks_utilization JSONB NOT NULL,
    average_dwell_time DECIMAL(10,2),
    snapshot_data JSONB NOT NULL
);

CREATE INDEX idx_snapshots_time ON yard_snapshots(snapshot_time);
```

---

## 6. Event Catalog

### Event Naming Convention

```
<CATEGORY>_<ENTITY>_<ACTION>
```

### 6.1 Ingestion Events (External Data Entry)

```
1.  GATE_CONTAINER_ARRIVED
2.  GATE_TRUCK_ENTERED
3.  GATE_TRUCK_EXITED
4.  VESSEL_BERTH_ARRIVED
5.  VESSEL_DISCHARGE_STARTED
6.  VESSEL_LOADING_STARTED
7.  EQUIPMENT_GPS_UPDATE
8.  EQUIPMENT_STATUS_CHANGED
9.  OPERATOR_SHIFT_STARTED
10. OPERATOR_SHIFT_ENDED
11. BOOKING_RECEIVED
12. CUSTOMS_STATUS_UPDATED
```

### 6.2 Digital Twin Events (State Changes)

```
13. TWIN_CONTAINER_ADDED
14. TWIN_CONTAINER_MOVED
15. TWIN_CONTAINER_REMOVED
16. TWIN_BLOCK_OCCUPANCY_CHANGED
17. TWIN_EQUIPMENT_LOCATION_UPDATED
18. TWIN_STATE_SYNCED
19. TWIN_SNAPSHOT_CREATED
```

### 6.3 ML Prediction Events

```
20. ML_DWELL_TIME_PREDICTED
21. ML_MOVE_TIME_PREDICTED
22. ML_CONGESTION_PREDICTED
23. ML_DELAY_RISK_PREDICTED
24. ML_EQUIPMENT_FAILURE_PREDICTED
25. ML_MODEL_RETRAIN_TRIGGERED
26. ML_MODEL_RETRAIN_COMPLETED
```

### 6.4 Rules Engine Events

```
27. RULE_VALIDATION_STARTED
28. RULE_VALIDATION_PASSED
29. RULE_VALIDATION_FAILED
30. RULE_VIOLATION_DETECTED
31. RULE_OVERRIDE_REQUESTED
32. RULE_OVERRIDE_APPROVED
33. RULE_OVERRIDE_REJECTED
```

### 6.5 Decision Events

```
34. DECISION_REQUESTED
35. DECISION_STORAGE_LOCATION_SCORED
36. DECISION_STORAGE_LOCATION_SELECTED
37. DECISION_EQUIPMENT_CANDIDATES_EVALUATED
38. DECISION_EQUIPMENT_SELECTED
39. DECISION_PATH_CALCULATED
40. DECISION_FINALIZED
41. DECISION_REJECTED
```

### 6.6 Task Lifecycle Events

```
42. TASK_CREATED
43. TASK_VALIDATED
44. TASK_ASSIGNED
45. TASK_QUEUED
46. TASK_STARTED
47. TASK_PROGRESS_UPDATE
48. TASK_PAUSED
49. TASK_RESUMED
50. TASK_COMPLETED
51. TASK_FAILED
52. TASK_CANCELLED
53. TASK_REASSIGNED
```

### 6.7 Execution Events

```
54. EQUIPMENT_COMMAND_SENT
55. EQUIPMENT_COMMAND_ACKNOWLEDGED
56. EQUIPMENT_MOVEMENT_STARTED
57. EQUIPMENT_ARRIVED_AT_PICKUP
58. EQUIPMENT_CONTAINER_LIFTED
59. EQUIPMENT_IN_TRANSIT
60. EQUIPMENT_ARRIVED_AT_DROPOFF
61. EQUIPMENT_CONTAINER_GROUNDED
62. EQUIPMENT_MOVEMENT_COMPLETED
63. TRUCK_ROUTING_STARTED
64. TRUCK_EN_ROUTE
65. TRUCK_ARRIVED_AT_DESTINATION
```

### 6.8 Feedback Events

```
66. FEEDBACK_PREDICTION_ACCURACY_LOGGED
67. FEEDBACK_TASK_PERFORMANCE_LOGGED
68. FEEDBACK_EQUIPMENT_EFFICIENCY_LOGGED
69. FEEDBACK_BLOCK_UTILIZATION_LOGGED
70. FEEDBACK_ANOMALY_DETECTED
71. FEEDBACK_REOPTIMIZATION_TRIGGERED
```

### 6.9 Exception Events

```
72. EXCEPTION_EQUIPMENT_BREAKDOWN
73. EXCEPTION_CONTAINER_DAMAGED
74. EXCEPTION_BLOCK_FULL
75. EXCEPTION_PATH_BLOCKED
76. EXCEPTION_WEATHER_ALERT
77. EXCEPTION_POWER_FAILURE
78. EXCEPTION_OPERATOR_UNAVAILABLE
79. EXCEPTION_CUSTOMS_HOLD
```

### Critical Event Flows

#### Flow 1: Container Arrival → Storage

```
GATE_CONTAINER_ARRIVED
  ↓
TWIN_CONTAINER_ADDED
  ↓
ML_DWELL_TIME_PREDICTED
  ↓
DECISION_REQUESTED
  ↓
RULE_VALIDATION_STARTED → RULE_VALIDATION_PASSED
  ↓
DECISION_STORAGE_LOCATION_SCORED
  ↓
DECISION_STORAGE_LOCATION_SELECTED
  ↓
DECISION_EQUIPMENT_CANDIDATES_EVALUATED
  ↓
ML_MOVE_TIME_PREDICTED
  ↓
DECISION_EQUIPMENT_SELECTED
  ↓
DECISION_PATH_CALCULATED
  ↓
DECISION_FINALIZED
  ↓
TASK_CREATED → TASK_ASSIGNED
  ↓
EQUIPMENT_COMMAND_SENT → EQUIPMENT_COMMAND_ACKNOWLEDGED
  ↓
TASK_STARTED → EQUIPMENT_MOVEMENT_STARTED
  ↓
EQUIPMENT_ARRIVED_AT_PICKUP → EQUIPMENT_CONTAINER_LIFTED
  ↓
EQUIPMENT_IN_TRANSIT
  ↓
EQUIPMENT_ARRIVED_AT_DROPOFF → EQUIPMENT_CONTAINER_GROUNDED
  ↓
EQUIPMENT_MOVEMENT_COMPLETED → TASK_COMPLETED
  ↓
TWIN_CONTAINER_MOVED → TWIN_BLOCK_OCCUPANCY_CHANGED
  ↓
FEEDBACK_PREDICTION_ACCURACY_LOGGED
```

---

## 7. Component Details

### 7.1 Event Ingestion Service

**Responsibility:** Normalize and validate external data, publish to Kafka

**Inputs:**
- Gate system API
- Equipment GPS feeds
- Vessel schedule updates
- TOS (Terminal Operating System) events

**Outputs:**
- Standardized events to Kafka topics

**Implementation:**
```python
# Key modules:
# - producers/gate_producer.py
# - producers/vessel_producer.py
# - producers/equipment_producer.py
# - api/ingestion_api.py (FastAPI endpoints)
```

**Key Functions:**
- Data normalization
- Schema validation
- Duplicate detection
- Event enrichment

---

### 7.2 Digital Twin Manager

**Responsibility:** Maintain real-time yard state

**State Storage:**
- **Hot State:** In-memory dictionaries/Redis
- **Cold State:** PostgreSQL

**Data Structures:**
```python
{
    "blocks": {
        "BLOCK_A1": {
            "occupancy": 45,
            "capacity": 100,
            "containers": ["MAEU123", "TCLU456", ...]
        }
    },
    "equipment": {
        "RTG_01": {
            "status": "BUSY",
            "location": "BLOCK_A1",
            "current_task": 12345
        }
    },
    "containers": {
        "MAEU123": {
            "location": "BLOCK_A1",
            "position": "R05-B03-T2"
        }
    }
}
```

**Key Operations:**
- State queries (<10ms)
- State updates
- Snapshot creation
- Database synchronization

---

### 7.3 ML Service

**Models:**
1. **Dwell Time Predictor**
   - Algorithm: Random Forest Regressor
   - Features (15): size, type, weight, customs_status, destination_type, arrival_hour, day_of_week, season, yard_occupancy, etc.
   - Target: dwell_time_hrs

2. **Move Time Predictor**
   - Algorithm: Random Forest Regressor
   - Features (12): distance, equipment_type, block_congestion, time_of_day, battery_level, etc.
   - Target: move_time_minutes

**Training Pipeline:**
```python
# 1. Feature extraction
# 2. Train/test split (80/20)
# 3. Model training
# 4. Cross-validation
# 5. Model persistence (.pkl)
# 6. Version management
```

**Prediction Serving:**
- Consume prediction requests from Kafka
- Load model from disk
- Extract features
- Predict
- Publish results

---

### 7.4 Rules Engine

**Business Rules:**

1. **Hazmat Segregation**
```python
if container.type == "HAZMAT":
    if not block.allows_hazmat:
        return REJECT
    if block.has_non_hazmat_containers:
        return REJECT
```

2. **Reefer Power Requirement**
```python
if container.type == "REEFER":
    if not block.has_power_supply:
        return REJECT
```

3. **Weight Limit**
```python
if container.weight_kg > block.max_weight_per_slot:
    return REJECT
if container.weight_kg > equipment.max_weight_capacity:
    return REJECT
```

4. **Capacity Check**
```python
if block.current_occupancy >= block.total_slots:
    return REJECT
```

5. **Stacking Rules**
```python
if target_tier > equipment.max_height_tiers:
    return REJECT
if heavier_container_on_top:
    return REJECT
```

---

### 7.5 Decision Engine

**Storage Location Scoring:**

```python
SCORE = (
    0.40 × distance_score +
    0.30 × utilization_score +
    0.20 × dwell_match_score +
    0.10 × zone_score
)

where:
    distance_score = 100 - (distance_meters / 10)
    utilization_score = 100 × (1 - occupancy_ratio)
    dwell_match_score = 100 if zone matches predicted dwell
    zone_score = 100 if container type matches block zone
```

**Equipment Selection Scoring:**

```python
SCORE = (
    0.50 × distance_score +
    0.20 × battery_score +
    0.20 × availability_score +
    0.10 × capability_score
)

where:
    distance_score = 100 - (distance_meters / 5)
    battery_score = battery_level_pct
    availability_score = 100 - (queued_tasks × 10)
    capability_score = 100 if can_handle_weight
```

**Decision Process:**
1. Get valid candidates (pass rules)
2. Score all candidates
3. Select highest score
4. Validate decision
5. Publish decision event

---

### 7.6 Task Orchestrator

**Task State Machine:**

```
PENDING → ASSIGNED → STARTED → IN_PROGRESS → COMPLETED
    ↓         ↓          ↓           ↓
CANCELLED  FAILED    PAUSED      FAILED
```

**Responsibilities:**
- Task creation from decisions
- Task queue management
- Task prioritization
- Task assignment to equipment
- Task lifecycle tracking
- Retry logic for failures

---

### 7.7 Equipment Dispatcher

**Functions:**
- Translate tasks into equipment commands
- Send commands via control API
- Track command acknowledgment
- Monitor execution progress
- Handle failures

**Command Format:**
```json
{
    "command_id": "uuid",
    "equipment_id": "RTG_01",
    "task_id": 12345,
    "action": "MOVE_CONTAINER",
    "parameters": {
        "container_id": "MAEU123",
        "from": "GATE",
        "to": "BLOCK_A1-R05-B03-T2",
        "path": [waypoint1, waypoint2, ...]
    },
    "priority": 2,
    "timeout_seconds": 600
}
```

---

### 7.8 Feedback Analyzer

**Responsibilities:**
- Collect actual outcomes
- Compare with predictions
- Calculate accuracy metrics
- Store feedback data
- Trigger model retraining

**Retraining Logic:**
```python
if feedback_samples >= 1000:
    trigger_retrain()
elif average_accuracy < 0.80:
    trigger_retrain()
elif days_since_last_train > 30:
    trigger_retrain()
```

---

## 8. Implementation Phases

### PHASE 1: Foundation (Weeks 1-2)

**Objectives:**
- Set up infrastructure
- Create database schema
- Establish Kafka topics
- Build basic data flow

**Tasks:**

**Week 1:**
- [ ] Set up Docker Compose with Kafka, Zookeeper, PostgreSQL
- [ ] Create all database tables and indexes
- [ ] Seed initial data (20 blocks, 10 equipment)
- [ ] Create Kafka topics with proper configuration
- [ ] Set up Kafka UI for monitoring

**Week 2:**
- [ ] Build event schema definitions (Pydantic models)
- [ ] Create base producer class
- [ ] Create base consumer class
- [ ] Implement event serialization/deserialization
- [ ] Build simple data generator for testing

**Deliverables:**
- Running infrastructure (`docker-compose up`)
- Database with seed data
- Kafka topics ready
- Shared libraries for events

**Success Criteria:**
- Can produce and consume test events
- Database queries respond in <50ms
- Kafka latency <100ms

---

### PHASE 2: Event Ingestion (Weeks 3-4)

**Objectives:**
- Build ingestion API
- Create event producers
- Validate and normalize data

**Tasks:**

**Week 3:**
- [ ] Create FastAPI application
- [ ] Build POST /events/gate endpoint
- [ ] Build POST /events/equipment endpoint
- [ ] Build POST /events/vessel endpoint
- [ ] Implement request validation

**Week 4:**
- [ ] Create GateEventProducer
- [ ] Create EquipmentEventProducer
- [ ] Create VesselEventProducer
- [ ] Add duplicate detection
- [ ] Build event enrichment logic

**Deliverables:**
- REST API for event ingestion
- Events flowing to Kafka
- API documentation (Swagger)

**Success Criteria:**
- API handles 100+ events/second
- All events validated before publishing
- Zero data loss

---

### PHASE 3: Digital Twin (Weeks 5-6)

**Objectives:**
- Build in-memory state
- Implement state updates
- Sync with database

**Tasks:**

**Week 5:**
- [ ] Create TwinState class
- [ ] Load blocks into memory on startup
- [ ] Load equipment into memory
- [ ] Implement container addition
- [ ] Implement location updates

**Week 6:**
- [ ] Build state consumer (listens to Kafka)
- [ ] Implement state query API
- [ ] Create periodic snapshot logic
- [ ] Add Redis caching (optional)
- [ ] Build state reconciliation

**Deliverables:**
- Real-time yard state
- State query API (<10ms response)
- Database sync running

**Success Criteria:**
- State updates in real-time
- Query latency <10ms
- State consistency 100%

---

### PHASE 4: Intelligence Layer (Weeks 7-9)

**Objectives:**
- Train ML models
- Build rules engine
- Integrate predictions

**Tasks:**

**Week 7:**
- [ ] Generate synthetic training data (10,000 records)
- [ ] Engineer features for dwell time
- [ ] Train dwell time model
- [ ] Evaluate model (RMSE, MAE, R²)
- [ ] Save model to disk

**Week 8:**
- [ ] Engineer features for move time
- [ ] Train move time model
- [ ] Evaluate model
- [ ] Build prediction service API
- [ ] Create prediction consumer

**Week 9:**
- [ ] Implement hazmat segregation rule
- [ ] Implement reefer power rule
- [ ] Implement weight limit rule
- [ ] Implement capacity check rule
- [ ] Build rules validation pipeline

**Deliverables:**
- Trained ML models (.pkl files)
- Prediction service running
- Rules engine operational

**Success Criteria:**
- Dwell time prediction accuracy >85%
- Move time prediction accuracy >90%
- Rules enforcement 100%

---

### PHASE 5: Decision Making (Weeks 10-11)

**Objectives:**
- Build decision engine
- Implement scoring algorithms
- Integrate rules + ML

**Tasks:**

**Week 10:**
- [ ] Create StorageLocationScorer
- [ ] Implement block scoring formula
- [ ] Create EquipmentSelector
- [ ] Implement equipment scoring formula
- [ ] Build path calculation (A* algorithm)

**Week 11:**
- [ ] Create DecisionEngine class
- [ ] Integrate rules validation
- [ ] Integrate ML predictions
- [ ] Build decision consumer
- [ ] Implement decision logging

**Deliverables:**
- Complete decision engine
- Optimal storage location selection
- Optimal equipment assignment

**Success Criteria:**
- Decisions made in <500ms
- Decision quality >90% optimal
- All decisions logged

---

### PHASE 6: Task Orchestration (Weeks 12-13)

**Objectives:**
- Create task management
- Build task queue
- Implement execution tracking

**Tasks:**

**Week 12:**
- [ ] Create TaskManager class
- [ ] Implement task state machine
- [ ] Build task queue (priority-based)
- [ ] Create task assignment logic
- [ ] Implement task consumer

**Week 13:**
- [ ] Build EquipmentDispatcher
- [ ] Create command formatter
- [ ] Implement acknowledgment handling
- [ ] Build execution simulator
- [ ] Add progress tracking

**Deliverables:**
- Full task lifecycle management
- Task queue operational
- Execution tracking working

**Success Criteria:**
- Tasks created from decisions
- Equipment assigned efficiently
- Task completion tracked

---

### PHASE 7: Feedback Loop (Weeks 14-15)

**Objectives:**
- Collect actual outcomes
- Analyze prediction accuracy
- Implement model retraining

**Tasks:**

**Week 14:**
- [ ] Create FeedbackCollector
- [ ] Compare predicted vs actual dwell times
- [ ] Compare predicted vs actual move times
- [ ] Calculate accuracy metrics
- [ ] Store in feedback_loop table

**Week 15:**
- [ ] Build model retraining script
- [ ] Implement retraining triggers
- [ ] Add model versioning
- [ ] Create A/B testing framework
- [ ] Build performance dashboard

**Deliverables:**
- Automated feedback collection
- Model retraining pipeline
- Performance tracking

**Success Criteria:**
- Feedback collected for all tasks
- Models retrained automatically
- Performance improving over time

---

### PHASE 8: API & Integration (Weeks 16-17)

**Objectives:**
- Build comprehensive API
- Create documentation
- Enable external integrations

**Tasks:**

**Week 16:**
- [ ] Create API Gateway (FastAPI)
- [ ] Build GET /yard/status endpoint
- [ ] Build GET /containers/{id} endpoint
- [ ] Build GET /tasks endpoint
- [ ] Build GET /equipment/status endpoint
- [ ] Build POST /tasks/manual endpoint

**Week 17:**
- [ ] Add authentication/authorization
- [ ] Create OpenAPI documentation
- [ ] Build Postman collection
- [ ] Add rate limiting
- [ ] Create integration guide

**Deliverables:**
- Production-ready API
- Complete documentation
- Integration examples

**Success Criteria:**
- API response time <200ms
- Documentation complete
- External systems can integrate

---

### PHASE 9: Testing & Optimization (Weeks 18-20)

**Objectives:**
- Comprehensive testing
- Performance optimization
- Production readiness

**Tasks:**

**Week 18:**
- [ ] Unit tests (80% coverage)
- [ ] Integration tests
- [ ] End-to-end tests
- [ ] Load testing (1000 containers/hour)
- [ ] Stress testing

**Week 19:**
- [ ] Performance profiling
- [ ] Database query optimization
- [ ] Kafka configuration tuning
- [ ] Memory optimization
- [ ] API caching

**Week 20:**
- [ ] Security audit
- [ ] Error handling review
- [ ] Logging enhancement
- [ ] Monitoring setup (Prometheus/Grafana)
- [ ] Documentation finalization

**Deliverables:**
- Test suite passing
- Performance optimized
- Production deployment guide

**Success Criteria:**
- All tests passing
- Performance targets met
- Security validated

---

## 9. Decision Logic

### Storage Location Decision Tree

```
Container Arrives
    ↓
Extract Features
    ├─ size, type, weight
    ├─ priority, customs_status
    ├─ destination_type
    └─ arrival_time
    ↓
ML: Predict Dwell Time
    ↓
Get All Blocks from Digital Twin
    ↓
Apply Business Rules
    ├─ Remove hazmat-incompatible blocks
    ├─ Remove full blocks
    ├─ Remove reefer blocks if no power needed
    ├─ Remove weight-exceeded blocks
    └─ Valid Blocks List
    ↓
Score Each Valid Block
    ├─ Distance Score: closer to gate = better
    ├─ Utilization Score: less full = better
    ├─ Dwell Match Score: zone matches predicted dwell
    └─ Zone Score: type matches block zone
    ↓
Select Highest Scoring Block
    ↓
Storage Location Decision
```

### Equipment Selection Logic

```
Storage Location Decided
    ↓
Get All Equipment from Digital Twin
    ↓
Apply Business Rules
    ├─ Remove equipment in maintenance
    ├─ Remove equipment with low battery (<20%)
    ├─ Remove equipment without capacity
    └─ Available Equipment List
    ↓
ML: Predict Move Time for Each
    ↓
Calculate Distance for Each
    ├─ Equipment current location
    ├─ Container pickup location
    └─ Storage location
    ↓
Score Each Equipment
    ├─ Distance Score: closer = better
    ├─ Battery Score: higher = better
    ├─ Queue Score: fewer tasks = better
    └─ Capability Score: perfect match = better
    ↓
Select Highest Scoring Equipment
    ↓
Equipment Assignment Decision
```

### Scoring Formulas (Detailed)

**Storage Location Score:**
```python
def score_block(block, container, distance, predicted_dwell):
    # Distance component (0-100, lower distance = higher score)
    distance_score = max(0, 100 - (distance / 10))
    
    # Utilization component (0-100, lower utilization = higher score)
    utilization = block.current_occupancy / block.total_slots
    utilization_score = 100 * (1 - utilization)
    
    # Dwell match component (0 or 100)
    if predicted_dwell < 24:  # Short stay
        dwell_match = 100 if block.zone == "IMPORT" else 0
    elif predicted_dwell < 72:  # Medium stay
        dwell_match = 100 if block.zone == "EXPORT" else 0
    else:  # Long stay
        dwell_match = 100 if block.zone == "STORAGE" else 0
    
    # Zone component (0 or 100)
    zone_match = 100 if matches_container_type(block, container) else 0
    
    # Weighted sum
    final_score = (
        0.40 * distance_score +
        0.30 * utilization_score +
        0.20 * dwell_match +
        0.10 * zone_match
    )
    
    return final_score
```

**Equipment Selection Score:**
```python
def score_equipment(equipment, distance, task_queue_length):
    # Distance component
    distance_score = max(0, 100 - (distance / 5))
    
    # Battery component
    battery_score = equipment.battery_level_pct
    
    # Availability component
    availability_score = max(0, 100 - (task_queue_length * 10))
    
    # Capability component
    capability_score = 100 if equipment.can_handle(container) else 0
    
    # Weighted sum
    final_score = (
        0.50 * distance_score +
        0.20 * battery_score +
        0.20 * availability_score +
        0.10 * capability_score
    )
    
    return final_score
```

---

## 10. Success Metrics

### Operational KPIs

1. **Yard Utilization**
   - Target: 85-95%
   - Current: TBD
   - Measure: (Occupied Slots / Total Slots) × 100

2. **Average Dwell Time**
   - Target: Reduce by 20% within 6 months
   - Baseline: 48 hours
   - Measure: AVG(actual_departure - arrival_timestamp)

3. **Equipment Utilization**
   - Target: 70-80%
   - Measure: (Active Time / Total Shift Time) × 100

4. **Average Move Distance**
   - Target: Minimize to <300m per move
   - Measure: AVG(actual_distance_m)

5. **Task Completion Rate**
   - Target: >98%
   - Measure: (Completed Tasks / Total Tasks) × 100

6. **Task Completion Time**
   - Target: Within 10% of estimate
   - Measure: |actual_duration - estimated_duration|

### ML Performance Metrics

1. **Dwell Time Prediction Accuracy**
   - Target: >85% within ±4 hours
   - Measure: 
     ```
     Accuracy = 1 - (|predicted - actual| / actual)
     MAE = AVG(|predicted - actual|)
     RMSE = SQRT(AVG((predicted - actual)²))
     ```

2. **Move Time Prediction Accuracy**
   - Target: >90% within ±2 minutes
   - Measure: Same as above

3. **Model Improvement Rate**
   - Target: 5% accuracy improvement per quarter
   - Measure: Quarter-over-quarter accuracy delta

### System Performance Metrics

1. **Event Processing Latency**
   - Target: <100ms (p95)
   - Measure: Time from event production to consumption

2. **Decision Making Time**
   - Target: <500ms (p95)
   - Measure: Time from decision request to decision finalized

3. **API Response Time**
   - Target: <200ms (p95)
   - Measure: HTTP request/response time

4. **Database Query Time**
   - Target: <50ms (p95)
   - Measure: Query execution time

5. **System Availability**
   - Target: 99.9% uptime
   - Measure: (Uptime / Total Time) × 100

### Business Impact Metrics

1. **Operational Cost Reduction**
   - Target: 15% reduction in fuel/electricity
   - Measure: Cost before vs after ATYard

2. **Customer Satisfaction**
   - Target: 95% on-time pickup
   - Measure: (Pickups Within SLA / Total Pickups) × 100

3. **Safety Incidents**
   - Target: Zero incidents
   - Measure: Count of equipment accidents

---

## 11. Project Structure

```
atyard/
│
├── docker/
│   ├── docker-compose.yml
│   ├── .env.example
│   └── README.md
│
├── database/
│   ├── migrations/
│   │   ├── 001_create_tables.sql
│   │   ├── 002_create_indexes.sql
│   │   └── 003_seed_data.sql
│   ├── schema/
│   │   └── complete_schema.sql
│   └── seeds/
│       ├── seed_blocks.py
│       ├── seed_equipment.py
│       └── generate_synthetic_data.py
│
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── kafka_config.py
│   └── database.py
│
├── shared/
│   ├── __init__.py
│   ├── events.py              # Event schemas
│   ├── models.py              # Pydantic models
│   ├── database_models.py     # SQLAlchemy models
│   ├── base_producer.py
│   ├── base_consumer.py
│   └── utils.py
│
├── services/
│   │
│   ├── event-ingestion/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── producers/
│   │   │   ├── gate_producer.py
│   │   │   ├── vessel_producer.py
│   │   │   └── equipment_producer.py
│   │   └── api/
│   │       └── ingestion_api.py
│   │
│   ├── digital-twin/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── twin_state.py
│   │   ├── state_manager.py
│   │   └── consumers/
│   │       └── state_consumer.py
│   │
│   ├── ml-service/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── models/
│   │   │   ├── dwell_time_model.pkl
│   │   │   └── move_time_model.pkl
│   │   ├── training/
│   │   │   ├── train_dwell.py
│   │   │   ├── train_move.py
│   │   │   └── feature_engineering.py
│   │   ├── prediction/
│   │   │   └── predictor.py
│   │   └── consumers/
│   │       └── prediction_consumer.py
│   │
│   ├── rules-engine/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── rules/
│   │   │   ├── hazmat_rules.py
│   │   │   ├── reefer_rules.py
│   │   │   ├── weight_rules.py
│   │   │   └── capacity_rules.py
│   │   └── consumers/
│   │       └── validation_consumer.py
│   │
│   ├── decision-engine/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── scoring/
│   │   │   ├── storage_scorer.py
│   │   │   └── equipment_scorer.py
│   │   ├── decision_maker.py
│   │   └── consumers/
│   │       └── decision_consumer.py
│   │
│   ├── task-orchestrator/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── task_manager.py
│   │   ├── queue_manager.py
│   │   ├── state_machine.py
│   │   └── consumers/
│   │       └── task_consumer.py
│   │
│   ├── equipment-dispatcher/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── dispatcher.py
│   │   ├── command_formatter.py
│   │   └── consumers/
│   │       └── command_consumer.py
│   │
│   └── feedback-analyzer/
│       ├── __init__.py
│       ├── main.py
│       ├── analyzer.py
│       ├── retraining_trigger.py
│       └── consumers/
│           └── feedback_consumer.py
│
├── api-gateway/
│   ├── __init__.py
│   ├── main.py
│   ├── routers/
│   │   ├── containers.py
│   │   ├── tasks.py
│   │   ├── equipment.py
│   │   ├── yard.py
│   │   └── predictions.py
│   └── middleware/
│       ├── auth.py
│       └── logging.py
│
├── simulators/
│   ├── __init__.py
│   ├── container_generator.py
│   ├── equipment_simulator.py
│   └── load_tester.py
│
├── tests/
│   ├── unit/
│   │   ├── test_scoring.py
│   │   ├── test_rules.py
│   │   └── test_ml.py
│   ├── integration/
│   │   ├── test_decision_flow.py
│   │   └── test_task_flow.py
│   └── e2e/
│       └── test_full_workflow.py
│
├── scripts/
│   ├── start_all.sh
│   ├── stop_all.sh
│   ├── create_topics.sh
│   ├── reset_db.sh
│   └── run_tests.sh
│
├── docs/
│   ├── API.md
│   ├── EVENTS.md
│   ├── DEPLOYMENT.md
│   ├── ARCHITECTURE.md
│   └── USER_GUIDE.md
│
├── monitoring/
│   ├── prometheus/
│   │   └── prometheus.yml
│   └── grafana/
│       └── dashboards/
│
├── requirements.txt
├── requirements-dev.txt
├── setup.py
├── README.md
├── .gitignore
└── .env.example
```

---

## 12. Getting Started

### Prerequisites

```bash
# Required software
- Docker 20.10+
- Docker Compose 2.0+
- Python 3.11+
- Git

# Optional
- Redis 7.0+
- Node.js (for frontend, if building UI)
```

### Quick Start

```bash
# 1. Clone repository
git clone https://github.com/your-org/atyard.git
cd atyard

# 2. Set up environment
cp .env.example .env
# Edit .env with your configuration

# 3. Start infrastructure
cd docker
docker-compose up -d

# 4. Verify services
docker-compose ps
# All services should show "Up"

# 5. Initialize database
python database/seeds/seed_blocks.py
python database/seeds/seed_equipment.py

# 6. Create Kafka topics
bash scripts/create_topics.sh

# 7. Install Python dependencies
pip install -r requirements.txt

# 8. Run a test
python simulators/container_generator.py
```

### Development Workflow

```bash
# Terminal 1: Start Kafka
cd docker && docker-compose up kafka zookeeper

# Terminal 2: Start PostgreSQL
docker-compose up postgres

# Terminal 3: Run Digital Twin
cd services/digital-twin
python main.py

# Terminal 4: Run ML Service
cd services/ml-service
python main.py

# Terminal 5: Send test event
curl -X POST http://localhost:8000/events/gate \
  -H "Content-Type: application/json" \
  -d '{
    "container_id": "TEST123",
    "size": "40FT",
    "type": "DRY",
    "weight_kg": 20000
  }'
```

### Testing

```bash
# Run all tests
pytest

# Run specific test suite
pytest tests/unit/
pytest tests/integration/
pytest tests/e2e/

# Run with coverage
pytest --cov=services --cov-report=html
```

### Deployment

```bash
# Build Docker images
docker build -t atyard/digital-twin:latest services/digital-twin/
docker build -t atyard/ml-service:latest services/ml-service/

# Deploy to Kubernetes (example)
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/deployments/
kubectl apply -f k8s/services/

# Scale services
kubectl scale deployment digital-twin --replicas=3
```

---

## Next Steps

### Choose Your Starting Point

**Option 1: Infrastructure First (Recommended)**
Start with Phase 1 - get Kafka, PostgreSQL, and basic event flow working.

**Option 2: Component Deep Dive**
Pick a specific service (e.g., ML Service) and build it fully first.

**Option 3: Prototype**
Build a minimal viable product with simplified versions of each component.

### What You Need From Me

Tell me which approach you prefer:

1. **"START PHASE 1"** - I'll give you complete Docker Compose configuration, database schema SQL, and Kafka setup scripts

2. **"SHOW ME [SERVICE_NAME]"** - I'll provide detailed implementation code for a specific service (e.g., "SHOW ME ML SERVICE")

3. **"BUILD PROTOTYPE"** - I'll create a simplified end-to-end demo you can run immediately

4. **"EXPLAIN [CONCEPT]"** - Deep dive into any specific aspect (e.g., "EXPLAIN EVENT FLOW", "EXPLAIN SCORING LOGIC")

---

## Appendix

### Key Design Decisions

1. **Why Kafka?**
   - Event sourcing for complete audit trail
   - Horizontal scalability
   - Decoupled architecture
   - Replay capability for debugging

2. **Why Dual State Storage?**
   - In-memory for ultra-fast queries (<10ms)
   - PostgreSQL for persistence and complex queries
   - Best of both worlds

3. **Why Hybrid AI?**
   - Rules ensure business constraints always met
   - ML optimizes within valid choices
   - Explainable decisions for operators

4. **Why Microservices?**
   - Independent scaling (e.g., scale ML service separately)
   - Independent deployment
   - Technology flexibility
   - Fault isolation

### Common Pitfalls to Avoid

1. **Don't skip the Digital Twin**
   - Tempting to query database directly
   - Will create performance bottleneck
   - In-memory state is critical

2. **Don't ignore idempotency**
   - Kafka may deliver duplicates
   - Consumers must handle gracefully
   - Use event_id for deduplication

3. **Don't overtrain ML models**
   - Risk overfitting to historical patterns
   - Validate on recent data
   - Monitor for drift

4. **Don't underestimate data quality**
   - Garbage in = garbage out
   - Validate thoroughly at ingestion
   - Monitor data distributions

### Resources

- **Kafka Documentation**: https://kafka.apache.org/documentation/
- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **SQLAlchemy**: https://www.sqlalchemy.org/
- **Scikit-learn**: https://scikit-learn.org/

---

**Document Version:** 1.0  
**Last Updated:** January 31, 2026  
**Status:** Ready for Implementation

---

*This roadmap is a living document. Update it as the project evolves.*
