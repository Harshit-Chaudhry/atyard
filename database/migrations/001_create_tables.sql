-- ============================================================
-- ATYard Database Schema
-- Version: 1.0
-- PostgreSQL 15+
-- ============================================================

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Enable PostGIS for GPS coordinates (optional)
CREATE EXTENSION IF NOT EXISTS postgis;

-- ============================================================
-- TABLE: containers
-- Purpose: Track all containers in the yard
-- ============================================================
CREATE TABLE containers (
    id VARCHAR(20) PRIMARY KEY,  -- Container number (e.g., MAEU123456)
    size VARCHAR(10) NOT NULL CHECK (size IN ('20FT', '40FT', '45FT')),
    type VARCHAR(20) NOT NULL CHECK (type IN ('DRY', 'REEFER', 'HAZMAT', 'OOG', 'TANK', 'FLAT_RACK')),
    weight_kg INTEGER NOT NULL CHECK (weight_kg > 0 AND weight_kg <= 45000),
    priority INTEGER NOT NULL DEFAULT 2 CHECK (priority BETWEEN 1 AND 3),
    cargo_type VARCHAR(50),
    temperature_required INTEGER,  -- For reefers (Celsius)
    hazmat_class VARCHAR(20) CHECK (hazmat_class IN ('CLASS_1', 'CLASS_2', 'CLASS_3', 'CLASS_4', 'CLASS_5', 'CLASS_6', 'CLASS_7', 'CLASS_8', 'CLASS_9')),
    customs_status VARCHAR(20) DEFAULT 'PENDING' CHECK (customs_status IN ('PENDING', 'CLEARED', 'HOLD', 'INSPECTION')),
    current_location VARCHAR(50),  -- Block ID or 'GATE' or 'VESSEL'
    current_position VARCHAR(20),  -- Format: R12-B05-T3
    destination_type VARCHAR(20) NOT NULL CHECK (destination_type IN ('EXPORT', 'IMPORT', 'TRANSHIP', 'EMPTY')),
    status VARCHAR(20) NOT NULL DEFAULT 'ARRIVED' CHECK (status IN ('ARRIVED', 'STORED', 'RETRIEVED', 'DEPARTED', 'ON_HOLD')),
    arrival_timestamp TIMESTAMP NOT NULL DEFAULT NOW(),
    expected_departure TIMESTAMP,
    actual_departure TIMESTAMP,
    dwell_time_predicted_hrs DECIMAL(10,2),
    dwell_time_actual_hrs DECIMAL(10,2),
    vessel_name VARCHAR(100),
    vessel_voyage VARCHAR(50),
    truck_id VARCHAR(50),
    booking_number VARCHAR(50),
    seal_number VARCHAR(50),
    line_operator VARCHAR(50),
    shipper_name VARCHAR(100),
    consignee_name VARCHAR(100),
    port_of_loading VARCHAR(50),
    port_of_discharge VARCHAR(50),
    final_destination VARCHAR(50),
    remarks TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Indexes for containers table
CREATE INDEX idx_containers_status ON containers(status);
CREATE INDEX idx_containers_location ON containers(current_location);
CREATE INDEX idx_containers_arrival ON containers(arrival_timestamp);
CREATE INDEX idx_containers_type ON containers(type);
CREATE INDEX idx_containers_destination ON containers(destination_type);
CREATE INDEX idx_containers_customs ON containers(customs_status);
CREATE INDEX idx_containers_vessel ON containers(vessel_name, vessel_voyage);

-- ============================================================
-- TABLE: yard_blocks
-- Purpose: Physical storage areas in the terminal yard
-- ============================================================
CREATE TABLE yard_blocks (
    id VARCHAR(20) PRIMARY KEY,  -- BLOCK_A1, BLOCK_B2, etc.
    zone VARCHAR(20) NOT NULL CHECK (zone IN ('IMPORT', 'EXPORT', 'REEFER', 'HAZMAT', 'EMPTY', 'STORAGE', 'TRANSHIP')),
    total_slots INTEGER NOT NULL CHECK (total_slots > 0),
    current_occupancy INTEGER NOT NULL DEFAULT 0 CHECK (current_occupancy >= 0 AND current_occupancy <= total_slots),
    rows INTEGER NOT NULL CHECK (rows > 0),
    bays INTEGER NOT NULL CHECK (bays > 0),
    tiers INTEGER NOT NULL CHECK (tiers > 0 AND tiers <= 6),
    allows_reefer BOOLEAN NOT NULL DEFAULT FALSE,
    allows_hazmat BOOLEAN NOT NULL DEFAULT FALSE,
    allows_oog BOOLEAN NOT NULL DEFAULT FALSE,
    has_power_supply BOOLEAN NOT NULL DEFAULT FALSE,
    power_outlets INTEGER DEFAULT 0,
    max_weight_per_slot INTEGER NOT NULL CHECK (max_weight_per_slot > 0),
    distance_from_gate_m INTEGER NOT NULL CHECK (distance_from_gate_m >= 0),
    distance_from_quay_m INTEGER NOT NULL CHECK (distance_from_quay_m >= 0),
    ground_type VARCHAR(20) CHECK (ground_type IN ('PAVED', 'GRAVEL', 'CONCRETE')),
    lighting BOOLEAN NOT NULL DEFAULT TRUE,
    status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE', 'MAINTENANCE', 'CLOSED', 'FULL')),
    surface_condition VARCHAR(20) CHECK (surface_condition IN ('EXCELLENT', 'GOOD', 'FAIR', 'POOR')),
    drainage VARCHAR(20) CHECK (drainage IN ('EXCELLENT', 'GOOD', 'FAIR', 'POOR')),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Indexes for yard_blocks table
CREATE INDEX idx_blocks_zone ON yard_blocks(zone);
CREATE INDEX idx_blocks_status ON yard_blocks(status);
CREATE INDEX idx_blocks_occupancy ON yard_blocks(current_occupancy);

-- ============================================================
-- TABLE: equipment
-- Purpose: Container Handling Equipment (CHE) inventory
-- ============================================================
CREATE TABLE equipment (
    id VARCHAR(20) PRIMARY KEY,  -- RTG_01, RS_05, etc.
    type VARCHAR(30) NOT NULL CHECK (type IN ('RTG', 'REACH_STACKER', 'FORKLIFT', 'YARD_TRUCK', 'EMPTY_HANDLER', 'TOP_LOADER')),
    manufacturer VARCHAR(50),
    model VARCHAR(50),
    year_manufactured INTEGER,
    status VARCHAR(20) NOT NULL DEFAULT 'IDLE' CHECK (status IN ('IDLE', 'BUSY', 'CHARGING', 'MAINTENANCE', 'OFFLINE', 'BREAKDOWN')),
    current_location VARCHAR(50),  -- Block ID
    current_position_gps POINT,  -- PostGIS geometry type (lat, long)
    max_weight_capacity_kg INTEGER NOT NULL CHECK (max_weight_capacity_kg > 0),
    max_height_tiers INTEGER NOT NULL CHECK (max_height_tiers > 0 AND max_height_tiers <= 6),
    battery_level_pct INTEGER DEFAULT 100 CHECK (battery_level_pct BETWEEN 0 AND 100),
    fuel_level_pct INTEGER DEFAULT 100 CHECK (fuel_level_pct BETWEEN 0 AND 100),
    fuel_type VARCHAR(20) CHECK (fuel_type IN ('DIESEL', 'ELECTRIC', 'HYBRID', 'LNG')),
    last_maintenance_date DATE,
    next_maintenance_due DATE,
    maintenance_hours_remaining INTEGER,
    current_task_id INTEGER,
    speed_kmh DECIMAL(5,2) CHECK (speed_kmh > 0 AND speed_kmh <= 50),
    operator_id VARCHAR(50),
    shift VARCHAR(20) CHECK (shift IN ('DAY', 'NIGHT', 'SWING')),
    total_hours_operated DECIMAL(10,2) DEFAULT 0,
    total_containers_moved INTEGER DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Indexes for equipment table
CREATE INDEX idx_equipment_status ON equipment(status);
CREATE INDEX idx_equipment_type ON equipment(type);
CREATE INDEX idx_equipment_location ON equipment(current_location);
CREATE INDEX idx_equipment_operator ON equipment(operator_id);

-- ============================================================
-- TABLE: tasks
-- Purpose: All container movement work orders
-- ============================================================
CREATE TABLE tasks (
    id SERIAL PRIMARY KEY,
    task_type VARCHAR(20) NOT NULL CHECK (task_type IN ('STORAGE', 'RETRIEVAL', 'RELOCATION', 'LOADING', 'UNLOADING', 'RESTOW', 'INSPECTION')),
    container_id VARCHAR(20) NOT NULL REFERENCES containers(id) ON DELETE RESTRICT,
    equipment_id VARCHAR(20) REFERENCES equipment(id) ON DELETE SET NULL,
    from_location VARCHAR(50),
    from_position VARCHAR(20),
    to_location VARCHAR(50) NOT NULL,
    to_position VARCHAR(20),
    status VARCHAR(20) NOT NULL DEFAULT 'PENDING' CHECK (status IN ('PENDING', 'ASSIGNED', 'QUEUED', 'IN_PROGRESS', 'PAUSED', 'COMPLETED', 'FAILED', 'CANCELLED')),
    priority INTEGER NOT NULL DEFAULT 2 CHECK (priority BETWEEN 1 AND 3),
    estimated_duration_min INTEGER CHECK (estimated_duration_min > 0),
    actual_duration_min INTEGER CHECK (actual_duration_min > 0),
    estimated_distance_m INTEGER CHECK (estimated_distance_m >= 0),
    actual_distance_m INTEGER CHECK (actual_distance_m >= 0),
    path_planned JSONB,  -- Array of waypoints: [{lat, lng, seq}, ...]
    path_actual JSONB,  -- GPS coordinates: [{lat, lng, timestamp}, ...]
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    assigned_at TIMESTAMP,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    failed_reason TEXT,
    cancelled_reason TEXT,
    assigned_by VARCHAR(50),  -- 'SYSTEM' or user ID
    blocking_tasks JSONB,  -- Array of task IDs that must complete first
    created_by VARCHAR(50) DEFAULT 'SYSTEM'
);

-- Indexes for tasks table
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_container ON tasks(container_id);
CREATE INDEX idx_tasks_equipment ON tasks(equipment_id);
CREATE INDEX idx_tasks_created ON tasks(created_at);
CREATE INDEX idx_tasks_priority ON tasks(priority, status);

-- ============================================================
-- TABLE: events
-- Purpose: Complete audit trail of all system events
-- ============================================================
CREATE TABLE events (
    id SERIAL PRIMARY KEY,
    event_id UUID NOT NULL UNIQUE DEFAULT uuid_generate_v4(),
    event_type VARCHAR(100) NOT NULL,
    event_source VARCHAR(50) NOT NULL CHECK (event_source IN ('GATE_SYSTEM', 'TOS', 'EQUIPMENT_GPS', 'OPERATOR', 'ML_ENGINE', 'RULES_ENGINE', 'DECISION_ENGINE', 'TASK_ORCHESTRATOR', 'DIGITAL_TWIN', 'API')),
    entity_type VARCHAR(50) CHECK (entity_type IN ('CONTAINER', 'EQUIPMENT', 'BLOCK', 'TASK', 'PREDICTION', 'DECISION', 'RULE')),
    entity_id VARCHAR(50),
    event_data JSONB NOT NULL,  -- Complete event payload
    correlation_id UUID,  -- Group related events
    causation_id UUID,  -- Event that caused this event
    version VARCHAR(10) DEFAULT '1.0',
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    processed_at TIMESTAMP,
    processor VARCHAR(50),  -- Which service processed it
    processing_duration_ms INTEGER
);

-- Indexes for events table
CREATE INDEX idx_events_type ON events(event_type);
CREATE INDEX idx_events_entity ON events(entity_type, entity_id);
CREATE INDEX idx_events_created ON events(created_at);
CREATE INDEX idx_events_correlation ON events(correlation_id);
CREATE INDEX idx_events_causation ON events(causation_id);
CREATE INDEX idx_events_source ON events(event_source);

-- ============================================================
-- TABLE: ml_predictions
-- Purpose: Store all ML predictions for analysis
-- ============================================================
CREATE TABLE ml_predictions (
    id SERIAL PRIMARY KEY,
    prediction_type VARCHAR(50) NOT NULL CHECK (prediction_type IN ('DWELL_TIME', 'MOVE_TIME', 'CONGESTION', 'DELAY_RISK', 'EQUIPMENT_FAILURE')),
    model_version VARCHAR(20) NOT NULL,
    model_algorithm VARCHAR(50),
    container_id VARCHAR(20) REFERENCES containers(id) ON DELETE CASCADE,
    task_id INTEGER REFERENCES tasks(id) ON DELETE CASCADE,
    equipment_id VARCHAR(20) REFERENCES equipment(id) ON DELETE CASCADE,
    features_used JSONB NOT NULL,  -- All feature values at prediction time
    predicted_value DECIMAL(10,2) NOT NULL,
    predicted_min DECIMAL(10,2),  -- Lower bound of prediction interval
    predicted_max DECIMAL(10,2),  -- Upper bound of prediction interval
    actual_value DECIMAL(10,2),
    error_value DECIMAL(10,2),  -- |predicted - actual|
    error_percentage DECIMAL(5,2),  -- (error / actual) * 100
    accuracy_score DECIMAL(5,2) CHECK (accuracy_score BETWEEN 0 AND 100),
    confidence_score DECIMAL(5,2) CHECK (confidence_score BETWEEN 0 AND 100),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Indexes for ml_predictions table
CREATE INDEX idx_predictions_type ON ml_predictions(prediction_type);
CREATE INDEX idx_predictions_container ON ml_predictions(container_id);
CREATE INDEX idx_predictions_task ON ml_predictions(task_id);
CREATE INDEX idx_predictions_created ON ml_predictions(created_at);
CREATE INDEX idx_predictions_model ON ml_predictions(model_version, prediction_type);

-- ============================================================
-- TABLE: rules_violations
-- Purpose: Track business rules violations
-- ============================================================
CREATE TABLE rules_violations (
    id SERIAL PRIMARY KEY,
    rule_name VARCHAR(100) NOT NULL,
    rule_category VARCHAR(50) CHECK (rule_category IN ('SAFETY', 'OPERATIONAL', 'REGULATORY', 'BUSINESS')),
    severity VARCHAR(20) NOT NULL CHECK (severity IN ('CRITICAL', 'WARNING', 'INFO')),
    entity_type VARCHAR(50) NOT NULL,
    entity_id VARCHAR(50) NOT NULL,
    violation_details JSONB NOT NULL,
    overridden BOOLEAN DEFAULT FALSE,
    override_reason TEXT,
    override_by VARCHAR(50),
    override_at TIMESTAMP,
    resolution_status VARCHAR(20) CHECK (resolution_status IN ('OPEN', 'RESOLVED', 'IGNORED')),
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Indexes for rules_violations table
CREATE INDEX idx_violations_severity ON rules_violations(severity);
CREATE INDEX idx_violations_entity ON rules_violations(entity_type, entity_id);
CREATE INDEX idx_violations_rule ON rules_violations(rule_name);
CREATE INDEX idx_violations_status ON rules_violations(resolution_status);

-- ============================================================
-- TABLE: feedback_loop
-- Purpose: Learning dataset for ML model improvement
-- ============================================================
CREATE TABLE feedback_loop (
    id SERIAL PRIMARY KEY,
    container_id VARCHAR(20) NOT NULL REFERENCES containers(id) ON DELETE CASCADE,
    task_id INTEGER REFERENCES tasks(id) ON DELETE CASCADE,
    feature_snapshot JSONB NOT NULL,  -- All features at decision time
    dwell_predicted DECIMAL(10,2),
    dwell_actual DECIMAL(10,2),
    dwell_error DECIMAL(10,2),
    move_time_predicted INTEGER,
    move_time_actual INTEGER,
    move_time_error INTEGER,
    storage_decision_block_id VARCHAR(20),
    storage_decision_score DECIMAL(5,2),
    storage_decision_rank INTEGER,  -- Was it 1st, 2nd, 3rd choice?
    equipment_decision_id VARCHAR(20),
    equipment_decision_score DECIMAL(5,2),
    equipment_decision_rank INTEGER,
    overall_task_efficiency DECIMAL(5,2),  -- 0-100 score
    used_for_training BOOLEAN DEFAULT FALSE,
    training_set VARCHAR(20) CHECK (training_set IN ('TRAIN', 'VALIDATION', 'TEST')),
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Indexes for feedback_loop table
CREATE INDEX idx_feedback_container ON feedback_loop(container_id);
CREATE INDEX idx_feedback_task ON feedback_loop(task_id);
CREATE INDEX idx_feedback_training ON feedback_loop(used_for_training);
CREATE INDEX idx_feedback_created ON feedback_loop(created_at);

-- ============================================================
-- TABLE: yard_snapshots
-- Purpose: Periodic full yard state captures
-- ============================================================
CREATE TABLE yard_snapshots (
    id SERIAL PRIMARY KEY,
    snapshot_time TIMESTAMP NOT NULL,
    total_containers INTEGER NOT NULL,
    containers_by_status JSONB,  -- {ARRIVED: 50, STORED: 200, ...}
    total_tasks_pending INTEGER NOT NULL,
    total_tasks_in_progress INTEGER NOT NULL,
    total_tasks_completed_today INTEGER NOT NULL,
    equipment_idle INTEGER NOT NULL,
    equipment_busy INTEGER NOT NULL,
    equipment_maintenance INTEGER NOT NULL,
    blocks_utilization JSONB NOT NULL,  -- {BLOCK_A1: 0.85, BLOCK_A2: 0.92, ...}
    average_dwell_time DECIMAL(10,2),
    average_move_time DECIMAL(10,2),
    total_moves_today INTEGER,
    snapshot_data JSONB NOT NULL,  -- Complete state dump
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Indexes for yard_snapshots table
CREATE INDEX idx_snapshots_time ON yard_snapshots(snapshot_time);

-- ============================================================
-- TABLE: decisions
-- Purpose: Log all automated decisions for audit
-- ============================================================
CREATE TABLE decisions (
    id SERIAL PRIMARY KEY,
    decision_id UUID NOT NULL UNIQUE DEFAULT uuid_generate_v4(),
    decision_type VARCHAR(50) NOT NULL CHECK (decision_type IN ('STORAGE_LOCATION', 'EQUIPMENT_SELECTION', 'PATH_ROUTING', 'TASK_PRIORITIZATION')),
    container_id VARCHAR(20) REFERENCES containers(id) ON DELETE CASCADE,
    task_id INTEGER REFERENCES tasks(id) ON DELETE CASCADE,
    candidates_evaluated JSONB NOT NULL,  -- All options considered with scores
    selected_option JSONB NOT NULL,  -- The chosen option
    selection_score DECIMAL(5,2) NOT NULL,
    rules_applied JSONB,  -- Which rules were checked
    ml_predictions_used JSONB,  -- Which ML predictions influenced decision
    decision_rationale TEXT,
    overridden BOOLEAN DEFAULT FALSE,
    override_reason TEXT,
    override_by VARCHAR(50),
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Indexes for decisions table
CREATE INDEX idx_decisions_type ON decisions(decision_type);
CREATE INDEX idx_decisions_container ON decisions(container_id);
CREATE INDEX idx_decisions_task ON decisions(task_id);
CREATE INDEX idx_decisions_created ON decisions(created_at);

-- ============================================================
-- TABLE: operators
-- Purpose: Track yard operators
-- ============================================================
CREATE TABLE operators (
    id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    phone VARCHAR(20),
    license_number VARCHAR(50),
    license_expiry DATE,
    certifications JSONB,  -- Array of certifications
    shift_preference VARCHAR(20) CHECK (shift_preference IN ('DAY', 'NIGHT', 'SWING', 'ANY')),
    status VARCHAR(20) DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE', 'ON_LEAVE', 'TRAINING', 'INACTIVE')),
    hire_date DATE,
    total_containers_moved INTEGER DEFAULT 0,
    average_efficiency_score DECIMAL(5,2),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Indexes for operators table
CREATE INDEX idx_operators_status ON operators(status);

-- ============================================================
-- TABLE: model_versions
-- Purpose: Track ML model versions and performance
-- ============================================================
CREATE TABLE model_versions (
    id SERIAL PRIMARY KEY,
    model_type VARCHAR(50) NOT NULL CHECK (model_type IN ('DWELL_TIME', 'MOVE_TIME', 'CONGESTION', 'DELAY_RISK', 'EQUIPMENT_FAILURE')),
    version VARCHAR(20) NOT NULL,
    algorithm VARCHAR(50) NOT NULL,
    hyperparameters JSONB,
    training_dataset_size INTEGER NOT NULL,
    training_date TIMESTAMP NOT NULL,
    validation_score JSONB,  -- {RMSE: 2.5, MAE: 1.8, R2: 0.92}
    test_score JSONB,
    feature_importance JSONB,
    model_path VARCHAR(200),
    is_active BOOLEAN DEFAULT FALSE,
    deployed_at TIMESTAMP,
    deprecated_at TIMESTAMP,
    created_by VARCHAR(50),
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Indexes for model_versions table
CREATE INDEX idx_models_type ON model_versions(model_type);
CREATE INDEX idx_models_active ON model_versions(is_active);

-- ============================================================
-- TRIGGERS
-- ============================================================

-- Auto-update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_containers_updated_at BEFORE UPDATE ON containers
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_yard_blocks_updated_at BEFORE UPDATE ON yard_blocks
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_equipment_updated_at BEFORE UPDATE ON equipment
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_operators_updated_at BEFORE UPDATE ON operators
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_ml_predictions_updated_at BEFORE UPDATE ON ml_predictions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================================
-- VIEWS
-- ============================================================

-- Active containers view
CREATE VIEW v_active_containers AS
SELECT 
    c.*,
    b.zone as block_zone,
    b.distance_from_gate_m,
    b.distance_from_quay_m
FROM containers c
LEFT JOIN yard_blocks b ON c.current_location = b.id
WHERE c.status IN ('ARRIVED', 'STORED');

-- Equipment availability view
CREATE VIEW v_equipment_availability AS
SELECT 
    type,
    COUNT(*) as total_count,
    SUM(CASE WHEN status = 'IDLE' THEN 1 ELSE 0 END) as idle_count,
    SUM(CASE WHEN status = 'BUSY' THEN 1 ELSE 0 END) as busy_count,
    SUM(CASE WHEN status = 'CHARGING' THEN 1 ELSE 0 END) as charging_count,
    SUM(CASE WHEN status = 'MAINTENANCE' THEN 1 ELSE 0 END) as maintenance_count,
    ROUND(AVG(battery_level_pct), 2) as avg_battery_level
FROM equipment
GROUP BY type;

-- Block utilization view
CREATE VIEW v_block_utilization AS
SELECT 
    id,
    zone,
    total_slots,
    current_occupancy,
    ROUND((current_occupancy::DECIMAL / total_slots * 100), 2) as utilization_pct,
    status,
    allows_reefer,
    allows_hazmat,
    has_power_supply
FROM yard_blocks
ORDER BY utilization_pct DESC;

-- Task performance view
CREATE VIEW v_task_performance AS
SELECT 
    task_type,
    status,
    COUNT(*) as task_count,
    AVG(actual_duration_min) as avg_duration_min,
    AVG(estimated_duration_min) as avg_estimated_min,
    AVG(ABS(actual_duration_min - estimated_duration_min)) as avg_error_min
FROM tasks
WHERE actual_duration_min IS NOT NULL AND estimated_duration_min IS NOT NULL
GROUP BY task_type, status;

-- ML prediction accuracy view
CREATE VIEW v_ml_accuracy AS
SELECT 
    prediction_type,
    model_version,
    COUNT(*) as total_predictions,
    AVG(accuracy_score) as avg_accuracy,
    AVG(confidence_score) as avg_confidence,
    AVG(error_percentage) as avg_error_pct
FROM ml_predictions
WHERE actual_value IS NOT NULL
GROUP BY prediction_type, model_version
ORDER BY prediction_type, model_version;

-- ============================================================
-- COMMENTS
-- ============================================================

COMMENT ON TABLE containers IS 'All containers in the yard with complete tracking information';
COMMENT ON TABLE yard_blocks IS 'Physical storage blocks in the terminal yard';
COMMENT ON TABLE equipment IS 'Container handling equipment inventory and status';
COMMENT ON TABLE tasks IS 'Work orders for container movements';
COMMENT ON TABLE events IS 'Complete event audit trail for the entire system';
COMMENT ON TABLE ml_predictions IS 'Machine learning predictions with accuracy tracking';
COMMENT ON TABLE feedback_loop IS 'Training data for continuous ML improvement';
COMMENT ON TABLE decisions IS 'Automated decision audit trail';

-- ============================================================
-- END OF SCHEMA
-- ============================================================
