-- ============================================================
-- ATYard Seed Data - Equipment (CHE)
-- Purpose: Create initial fleet of 15 pieces of equipment
-- ============================================================

-- Rubber Tyred Gantry Cranes (RTGs) - 5 units
INSERT INTO equipment (id, type, manufacturer, model, year_manufactured, status, current_location, max_weight_capacity_kg, max_height_tiers, battery_level_pct, fuel_level_pct, fuel_type, speed_kmh, shift) VALUES
('RTG_01', 'RTG', 'Konecranes', 'RTG-E5', 2022, 'IDLE', 'BLOCK_A1', 45000, 6, 95, NULL, 'ELECTRIC', 8.0, 'DAY'),
('RTG_02', 'RTG', 'Konecranes', 'RTG-E5', 2022, 'IDLE', 'BLOCK_A2', 45000, 6, 88, NULL, 'ELECTRIC', 8.0, 'DAY'),
('RTG_03', 'RTG', 'ZPMC', 'RTG-H6', 2021, 'IDLE', 'BLOCK_B1', 45000, 6, 92, NULL, 'ELECTRIC', 7.5, 'DAY'),
('RTG_04', 'RTG', 'ZPMC', 'RTG-H6', 2021, 'IDLE', 'BLOCK_B2', 45000, 6, 90, NULL, 'ELECTRIC', 7.5, 'DAY'),
('RTG_05', 'RTG', 'Konecranes', 'RTG-E5', 2020, 'CHARGING', NULL, 45000, 6, 45, NULL, 'ELECTRIC', 8.0, 'DAY');

-- Set next maintenance dates for RTGs (in 90 days)
UPDATE equipment SET 
    last_maintenance_date = CURRENT_DATE - INTERVAL '30 days',
    next_maintenance_due = CURRENT_DATE + INTERVAL '90 days',
    maintenance_hours_remaining = 500
WHERE type = 'RTG';

-- Reach Stackers - 4 units
INSERT INTO equipment (id, type, manufacturer, model, year_manufactured, status, current_location, max_weight_capacity_kg, max_height_tiers, battery_level_pct, fuel_level_pct, fuel_type, speed_kmh, shift) VALUES
('RS_01', 'REACH_STACKER', 'Kalmar', 'DRG450-75S6', 2023, 'IDLE', 'BLOCK_R1', 45000, 5, NULL, 85, 'DIESEL', 12.0, 'DAY'),
('RS_02', 'REACH_STACKER', 'Kalmar', 'DRG450-75S6', 2023, 'IDLE', 'BLOCK_R2', 45000, 5, NULL, 92, 'DIESEL', 12.0, 'DAY'),
('RS_03', 'REACH_STACKER', 'CVS Ferrari', 'F478', 2022, 'IDLE', 'BLOCK_S1', 45000, 5, NULL, 78, 'DIESEL', 11.5, 'DAY'),
('RS_04', 'REACH_STACKER', 'CVS Ferrari', 'F478', 2021, 'MAINTENANCE', NULL, 45000, 5, NULL, 60, 'DIESEL', 11.5, NULL);

-- Set next maintenance dates for Reach Stackers (in 60 days)
UPDATE equipment SET 
    last_maintenance_date = CURRENT_DATE - INTERVAL '20 days',
    next_maintenance_due = CURRENT_DATE + INTERVAL '60 days',
    maintenance_hours_remaining = 350
WHERE type = 'REACH_STACKER' AND status != 'MAINTENANCE';

-- Empty Handlers - 3 units
INSERT INTO equipment (id, type, manufacturer, model, year_manufactured, status, current_location, max_weight_capacity_kg, max_height_tiers, battery_level_pct, fuel_level_pct, fuel_type, speed_kmh, shift) VALUES
('EH_01', 'EMPTY_HANDLER', 'Hyster', 'H1150HDS', 2023, 'IDLE', 'BLOCK_E1', 11000, 6, NULL, 88, 'DIESEL', 15.0, 'DAY'),
('EH_02', 'EMPTY_HANDLER', 'Hyster', 'H1150HDS', 2022, 'IDLE', 'BLOCK_E1', 11000, 6, NULL, 90, 'DIESEL', 15.0, 'DAY'),
('EH_03', 'EMPTY_HANDLER', 'Taylor', 'TEC950L', 2021, 'IDLE', 'BLOCK_E2', 11000, 6, NULL, 75, 'DIESEL', 14.5, 'DAY');

-- Set next maintenance dates for Empty Handlers (in 45 days)
UPDATE equipment SET 
    last_maintenance_date = CURRENT_DATE - INTERVAL '15 days',
    next_maintenance_due = CURRENT_DATE + INTERVAL '45 days',
    maintenance_hours_remaining = 250
WHERE type = 'EMPTY_HANDLER';

-- Yard Trucks - 3 units
INSERT INTO equipment (id, type, manufacturer, model, year_manufactured, status, current_location, max_weight_capacity_kg, max_height_tiers, battery_level_pct, fuel_level_pct, fuel_type, speed_kmh, shift) VALUES
('YT_01', 'YARD_TRUCK', 'Terberg', 'YT222', 2023, 'IDLE', 'GATE', 45000, 1, NULL, 95, 'DIESEL', 25.0, 'DAY'),
('YT_02', 'YARD_TRUCK', 'Terberg', 'YT222', 2022, 'IDLE', 'GATE', 45000, 1, NULL, 88, 'DIESEL', 25.0, 'DAY'),
('YT_03', 'YARD_TRUCK', 'Kalmar', 'Ottawa T2', 2021, 'IDLE', 'BLOCK_B1', 45000, 1, NULL, 82, 'DIESEL', 24.0, 'DAY');

-- Set next maintenance dates for Yard Trucks (in 30 days)
UPDATE equipment SET 
    last_maintenance_date = CURRENT_DATE - INTERVAL '10 days',
    next_maintenance_due = CURRENT_DATE + INTERVAL '30 days',
    maintenance_hours_remaining = 150
WHERE type = 'YARD_TRUCK';

-- Initialize operating statistics for all equipment
UPDATE equipment SET 
    total_hours_operated = FLOOR(RANDOM() * 1000 + 500),
    total_containers_moved = FLOOR(RANDOM() * 5000 + 2000)
WHERE total_hours_operated IS NULL;

-- Equipment Fleet Summary
SELECT 
    type,
    COUNT(*) as count,
    SUM(CASE WHEN status = 'IDLE' THEN 1 ELSE 0 END) as idle,
    SUM(CASE WHEN status = 'BUSY' THEN 1 ELSE 0 END) as busy,
    SUM(CASE WHEN status = 'CHARGING' THEN 1 ELSE 0 END) as charging,
    SUM(CASE WHEN status = 'MAINTENANCE' THEN 1 ELSE 0 END) as maintenance,
    ROUND(AVG(COALESCE(battery_level_pct, fuel_level_pct)), 2) as avg_power_pct
FROM equipment
GROUP BY type
ORDER BY type;

-- Expected Output:
-- EMPTY_HANDLER    | 3  | 3 | 0 | 0 | 0 | 84.33
-- REACH_STACKER    | 4  | 3 | 0 | 0 | 1 | 78.75
-- RTG              | 5  | 4 | 0 | 1 | 0 | 81.00
-- YARD_TRUCK       | 3  | 3 | 0 | 0 | 0 | 88.33
-- TOTAL            | 15 | 13| 0 | 1 | 1 | 83.00

-- Verify all equipment
SELECT 
    id,
    type,
    status,
    current_location,
    COALESCE(battery_level_pct, fuel_level_pct) as power_level,
    fuel_type,
    next_maintenance_due
FROM equipment
ORDER BY type, id;
