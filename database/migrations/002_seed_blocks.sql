-- ============================================================
-- ATYard Seed Data - Yard Blocks
-- Purpose: Create initial yard layout with 20 blocks
-- ============================================================

-- Import Zone Blocks (near gate)
INSERT INTO yard_blocks (id, zone, total_slots, rows, bays, tiers, allows_reefer, allows_hazmat, allows_oog, has_power_supply, power_outlets, max_weight_per_slot, distance_from_gate_m, distance_from_quay_m, ground_type, lighting, status, surface_condition, drainage) VALUES
('BLOCK_A1', 'IMPORT', 100, 10, 10, 5, FALSE, FALSE, FALSE, FALSE, 0, 35000, 50, 800, 'PAVED', TRUE, 'ACTIVE', 'EXCELLENT', 'EXCELLENT'),
('BLOCK_A2', 'IMPORT', 120, 12, 10, 5, FALSE, FALSE, FALSE, FALSE, 0, 35000, 75, 825, 'PAVED', TRUE, 'ACTIVE', 'EXCELLENT', 'EXCELLENT'),
('BLOCK_A3', 'IMPORT', 100, 10, 10, 5, FALSE, FALSE, FALSE, FALSE, 0, 35000, 100, 850, 'PAVED', TRUE, 'ACTIVE', 'GOOD', 'GOOD'),
('BLOCK_A4', 'IMPORT', 80, 8, 10, 4, FALSE, FALSE, TRUE, FALSE, 0, 40000, 125, 875, 'PAVED', TRUE, 'ACTIVE', 'GOOD', 'GOOD');

-- Export Zone Blocks (near quay)
INSERT INTO yard_blocks (id, zone, total_slots, rows, bays, tiers, allows_reefer, allows_hazmat, allows_oog, has_power_supply, power_outlets, max_weight_per_slot, distance_from_gate_m, distance_from_quay_m, ground_type, lighting, status, surface_condition, drainage) VALUES
('BLOCK_B1', 'EXPORT', 150, 15, 10, 5, FALSE, FALSE, FALSE, FALSE, 0, 35000, 600, 50, 'PAVED', TRUE, 'ACTIVE', 'EXCELLENT', 'EXCELLENT'),
('BLOCK_B2', 'EXPORT', 150, 15, 10, 5, FALSE, FALSE, FALSE, FALSE, 0, 35000, 625, 75, 'PAVED', TRUE, 'ACTIVE', 'EXCELLENT', 'EXCELLENT'),
('BLOCK_B3', 'EXPORT', 120, 12, 10, 5, FALSE, FALSE, FALSE, FALSE, 0, 35000, 650, 100, 'PAVED', TRUE, 'ACTIVE', 'GOOD', 'GOOD'),
('BLOCK_B4', 'EXPORT', 100, 10, 10, 5, FALSE, FALSE, TRUE, FALSE, 0, 40000, 675, 125, 'PAVED', TRUE, 'ACTIVE', 'GOOD', 'GOOD');

-- Reefer Zone Blocks (with power supply)
INSERT INTO yard_blocks (id, zone, total_slots, rows, bays, tiers, allows_reefer, allows_hazmat, allows_oog, has_power_supply, power_outlets, max_weight_per_slot, distance_from_gate_m, distance_from_quay_m, ground_type, lighting, status, surface_condition, drainage) VALUES
('BLOCK_R1', 'REEFER', 60, 6, 10, 3, TRUE, FALSE, FALSE, TRUE, 60, 35000, 300, 400, 'PAVED', TRUE, 'ACTIVE', 'EXCELLENT', 'EXCELLENT'),
('BLOCK_R2', 'REEFER', 60, 6, 10, 3, TRUE, FALSE, FALSE, TRUE, 60, 35000, 325, 425, 'PAVED', TRUE, 'ACTIVE', 'EXCELLENT', 'EXCELLENT'),
('BLOCK_R3', 'REEFER', 50, 5, 10, 3, TRUE, FALSE, FALSE, TRUE, 50, 35000, 350, 450, 'PAVED', TRUE, 'ACTIVE', 'GOOD', 'GOOD');

-- Hazmat Zone Blocks (segregated area)
INSERT INTO yard_blocks (id, zone, total_slots, rows, bays, tiers, allows_reefer, allows_hazmat, allows_oog, has_power_supply, power_outlets, max_weight_per_slot, distance_from_gate_m, distance_from_quay_m, ground_type, lighting, status, surface_condition, drainage) VALUES
('BLOCK_H1', 'HAZMAT', 40, 8, 5, 2, FALSE, TRUE, FALSE, FALSE, 0, 30000, 900, 900, 'CONCRETE', TRUE, 'ACTIVE', 'EXCELLENT', 'EXCELLENT'),
('BLOCK_H2', 'HAZMAT', 40, 8, 5, 2, FALSE, TRUE, FALSE, FALSE, 0, 30000, 925, 925, 'CONCRETE', TRUE, 'ACTIVE', 'EXCELLENT', 'EXCELLENT');

-- Empty Container Zone
INSERT INTO yard_blocks (id, zone, total_slots, rows, bays, tiers, allows_reefer, allows_hazmat, allows_oog, has_power_supply, power_outlets, max_weight_per_slot, distance_from_gate_m, distance_from_quay_m, ground_type, lighting, status, surface_condition, drainage) VALUES
('BLOCK_E1', 'EMPTY', 200, 20, 10, 6, FALSE, FALSE, FALSE, FALSE, 0, 5000, 200, 700, 'GRAVEL', TRUE, 'ACTIVE', 'FAIR', 'FAIR'),
('BLOCK_E2', 'EMPTY', 200, 20, 10, 6, FALSE, FALSE, FALSE, FALSE, 0, 5000, 225, 725, 'GRAVEL', TRUE, 'ACTIVE', 'FAIR', 'FAIR');

-- Long-term Storage Zone
INSERT INTO yard_blocks (id, zone, total_slots, rows, bays, tiers, allows_reefer, allows_hazmat, allows_oog, has_power_supply, power_outlets, max_weight_per_slot, distance_from_gate_m, distance_from_quay_m, ground_type, lighting, status, surface_condition, drainage) VALUES
('BLOCK_S1', 'STORAGE', 150, 15, 10, 5, FALSE, FALSE, FALSE, FALSE, 0, 35000, 500, 600, 'PAVED', TRUE, 'ACTIVE', 'GOOD', 'GOOD'),
('BLOCK_S2', 'STORAGE', 150, 15, 10, 5, FALSE, FALSE, FALSE, FALSE, 0, 35000, 525, 625, 'PAVED', TRUE, 'ACTIVE', 'GOOD', 'GOOD');

-- Transhipment Zone
INSERT INTO yard_blocks (id, zone, total_slots, rows, bays, tiers, allows_reefer, allows_hazmat, allows_oog, has_power_supply, power_outlets, max_weight_per_slot, distance_from_gate_m, distance_from_quay_m, ground_type, lighting, status, surface_condition, drainage) VALUES
('BLOCK_T1', 'TRANSHIP', 100, 10, 10, 5, FALSE, FALSE, FALSE, FALSE, 0, 35000, 400, 300, 'PAVED', TRUE, 'ACTIVE', 'EXCELLENT', 'EXCELLENT'),
('BLOCK_T2', 'TRANSHIP', 100, 10, 10, 5, FALSE, FALSE, FALSE, FALSE, 0, 35000, 425, 325, 'PAVED', TRUE, 'ACTIVE', 'EXCELLENT', 'EXCELLENT');

-- Summary Query
SELECT 
    zone,
    COUNT(*) as block_count,
    SUM(total_slots) as total_capacity
FROM yard_blocks
GROUP BY zone
ORDER BY zone;

-- Expected Output:
-- EMPTY     | 2  | 400
-- EXPORT    | 4  | 520
-- HAZMAT    | 2  | 80
-- IMPORT    | 4  | 400
-- REEFER    | 3  | 170
-- STORAGE   | 2  | 300
-- TRANSHIP  | 2  | 200
-- TOTAL     | 20 | 2070 slots
