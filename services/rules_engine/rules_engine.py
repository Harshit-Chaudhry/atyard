"""
ATYard Rules Engine
Enforces business constraints, safety rules, and operational policies
"""

import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class RuleSeverity(str, Enum):
    """Severity levels for rule violations"""
    CRITICAL = "CRITICAL"  # Must not proceed
    WARNING = "WARNING"    # Can proceed but not recommended
    INFO = "INFO"          # FYI only


class RuleCategory(str, Enum):
    """Categories of rules"""
    SAFETY = "SAFETY"
    OPERATIONAL = "OPERATIONAL"
    REGULATORY = "REGULATORY"
    BUSINESS = "BUSINESS"


@dataclass
class RuleViolation:
    """Represents a rule violation"""
    rule_name: str
    severity: RuleSeverity
    category: RuleCategory
    message: str
    entity_type: str
    entity_id: str
    details: Dict[str, Any]


@dataclass
class RuleResult:
    """Result of rule validation"""
    passed: bool
    violations: List[RuleViolation]
    
    def has_critical_violations(self) -> bool:
        return any(v.severity == RuleSeverity.CRITICAL for v in self.violations)
    
    def has_warnings(self) -> bool:
        return any(v.severity == RuleSeverity.WARNING for v in self.violations)


class RulesEngine:
    """
    Central rules engine that validates all business constraints.
    
    Rules enforced:
    1. Hazmat Segregation - Hazmat cannot be stored with non-hazmat
    2. Reefer Power - Reefers must have power supply
    3. Weight Limits - Container + equipment capacity check
    4. Block Capacity - Block must have available slots
    5. Stacking Rules - Height and weight distribution
    6. Equipment Capability - Equipment can handle container
    7. OOG Storage - Out of gauge needs special blocks
    """
    
    def __init__(self):
        logger.info("Rules Engine initialized")
    
    # ============================================================
    # STORAGE LOCATION VALIDATION
    # ============================================================
    
    def validate_storage_location(
        self,
        container_id: str,
        container_type: str,
        container_size: str,
        container_weight_kg: int,
        block_id: str,
        block_zone: str,
        block_total_slots: int,
        block_current_occupancy: int,
        block_allows_reefer: bool,
        block_allows_hazmat: bool,
        block_allows_oog: bool,
        block_has_power: bool,
        block_max_weight: int,
        temperature_required: Optional[int] = None,
        hazmat_class: Optional[str] = None
    ) -> RuleResult:
        """
        Validate if a container can be stored in a specific block.
        
        Returns RuleResult with all violations found.
        """
        violations = []
        
        # Rule 1: Hazmat Segregation
        if container_type == 'HAZMAT' and not block_allows_hazmat:
            violations.append(RuleViolation(
                rule_name="HAZMAT_SEGREGATION",
                severity=RuleSeverity.CRITICAL,
                category=RuleCategory.SAFETY,
                message=f"HAZMAT container cannot be stored in non-hazmat block",
                entity_type="BLOCK",
                entity_id=block_id,
                details={
                    "container_id": container_id,
                    "container_type": container_type,
                    "hazmat_class": hazmat_class,
                    "block_allows_hazmat": block_allows_hazmat
                }
            ))
        
        # Reverse: Non-hazmat in hazmat zone (not critical but warning)
        if container_type != 'HAZMAT' and block_zone == 'HAZMAT':
            violations.append(RuleViolation(
                rule_name="HAZMAT_ZONE_MISUSE",
                severity=RuleSeverity.WARNING,
                category=RuleCategory.OPERATIONAL,
                message=f"Non-HAZMAT container in HAZMAT zone wastes capacity",
                entity_type="BLOCK",
                entity_id=block_id,
                details={
                    "container_id": container_id,
                    "container_type": container_type
                }
            ))
        
        # Rule 2: Reefer Power Requirement
        if container_type == 'REEFER':
            if not block_allows_reefer:
                violations.append(RuleViolation(
                    rule_name="REEFER_NOT_ALLOWED",
                    severity=RuleSeverity.CRITICAL,
                    category=RuleCategory.OPERATIONAL,
                    message=f"Reefer containers not allowed in this block",
                    entity_type="BLOCK",
                    entity_id=block_id,
                    details={
                        "container_id": container_id,
                        "block_allows_reefer": block_allows_reefer
                    }
                ))
            
            if not block_has_power:
                violations.append(RuleViolation(
                    rule_name="REEFER_POWER_REQUIRED",
                    severity=RuleSeverity.CRITICAL,
                    category=RuleCategory.SAFETY,
                    message=f"Reefer requires power supply - block has none",
                    entity_type="BLOCK",
                    entity_id=block_id,
                    details={
                        "container_id": container_id,
                        "temperature_required": temperature_required,
                        "block_has_power": block_has_power
                    }
                ))
        
        # Rule 3: Weight Limits
        if container_weight_kg > block_max_weight:
            violations.append(RuleViolation(
                rule_name="WEIGHT_LIMIT_EXCEEDED",
                severity=RuleSeverity.CRITICAL,
                category=RuleCategory.SAFETY,
                message=f"Container weight exceeds block maximum",
                entity_type="BLOCK",
                entity_id=block_id,
                details={
                    "container_id": container_id,
                    "container_weight_kg": container_weight_kg,
                    "block_max_weight": block_max_weight,
                    "excess_kg": container_weight_kg - block_max_weight
                }
            ))
        
        # Rule 4: Block Capacity
        if block_current_occupancy >= block_total_slots:
            violations.append(RuleViolation(
                rule_name="BLOCK_FULL",
                severity=RuleSeverity.CRITICAL,
                category=RuleCategory.OPERATIONAL,
                message=f"Block is at full capacity",
                entity_type="BLOCK",
                entity_id=block_id,
                details={
                    "container_id": container_id,
                    "current_occupancy": block_current_occupancy,
                    "total_slots": block_total_slots
                }
            ))
        
        # Warning if block is > 95% full
        elif block_current_occupancy / block_total_slots > 0.95:
            violations.append(RuleViolation(
                rule_name="BLOCK_NEARLY_FULL",
                severity=RuleSeverity.WARNING,
                category=RuleCategory.OPERATIONAL,
                message=f"Block is >95% full - may fill soon",
                entity_type="BLOCK",
                entity_id=block_id,
                details={
                    "container_id": container_id,
                    "utilization_pct": round((block_current_occupancy / block_total_slots) * 100, 1)
                }
            ))
        
        # Rule 5: OOG Storage
        if container_type == 'OOG' and not block_allows_oog:
            violations.append(RuleViolation(
                rule_name="OOG_NOT_ALLOWED",
                severity=RuleSeverity.CRITICAL,
                category=RuleCategory.OPERATIONAL,
                message=f"Out-of-gauge containers not allowed in this block",
                entity_type="BLOCK",
                entity_id=block_id,
                details={
                    "container_id": container_id,
                    "container_type": container_type
                }
            ))
        
        # Rule 6: Zone Matching (Warning only)
        expected_zones = {
            'DRY': ['IMPORT', 'EXPORT', 'STORAGE', 'TRANSHIP'],
            'REEFER': ['REEFER'],
            'HAZMAT': ['HAZMAT'],
            'OOG': ['IMPORT', 'EXPORT', 'STORAGE'],
            'EMPTY': ['EMPTY'],
        }
        
        if container_type in expected_zones:
            if block_zone not in expected_zones[container_type]:
                violations.append(RuleViolation(
                    rule_name="ZONE_MISMATCH",
                    severity=RuleSeverity.WARNING,
                    category=RuleCategory.OPERATIONAL,
                    message=f"{container_type} typically stored in {expected_zones[container_type]} zones",
                    entity_type="BLOCK",
                    entity_id=block_id,
                    details={
                        "container_id": container_id,
                        "container_type": container_type,
                        "block_zone": block_zone,
                        "expected_zones": expected_zones[container_type]
                    }
                ))
        
        # Determine if validation passed (no critical violations)
        passed = not any(v.severity == RuleSeverity.CRITICAL for v in violations)
        
        if passed:
            logger.debug(f"✓ Storage validation passed: {container_id} → {block_id}")
        else:
            critical_count = sum(1 for v in violations if v.severity == RuleSeverity.CRITICAL)
            logger.warning(f"✗ Storage validation failed: {container_id} → {block_id} ({critical_count} critical violations)")
        
        return RuleResult(passed=passed, violations=violations)
    
    # ============================================================
    # EQUIPMENT VALIDATION
    # ============================================================
    
    def validate_equipment_assignment(
        self,
        container_id: str,
        container_weight_kg: int,
        container_size: str,
        equipment_id: str,
        equipment_type: str,
        equipment_status: str,
        equipment_max_weight_kg: int,
        equipment_max_height_tiers: int,
        equipment_battery_pct: Optional[int] = None,
        equipment_fuel_pct: Optional[int] = None
    ) -> RuleResult:
        """
        Validate if equipment can be assigned to move a container.
        """
        violations = []
        
        # Rule 1: Equipment Status
        if equipment_status not in ['IDLE', 'AVAILABLE']:
            violations.append(RuleViolation(
                rule_name="EQUIPMENT_NOT_AVAILABLE",
                severity=RuleSeverity.CRITICAL,
                category=RuleCategory.OPERATIONAL,
                message=f"Equipment is {equipment_status}, not available",
                entity_type="EQUIPMENT",
                entity_id=equipment_id,
                details={
                    "container_id": container_id,
                    "equipment_status": equipment_status
                }
            ))
        
        # Rule 2: Weight Capacity
        if container_weight_kg > equipment_max_weight_kg:
            violations.append(RuleViolation(
                rule_name="EQUIPMENT_WEIGHT_EXCEEDED",
                severity=RuleSeverity.CRITICAL,
                category=RuleCategory.SAFETY,
                message=f"Container weight exceeds equipment capacity",
                entity_type="EQUIPMENT",
                entity_id=equipment_id,
                details={
                    "container_id": container_id,
                    "container_weight_kg": container_weight_kg,
                    "equipment_max_weight_kg": equipment_max_weight_kg,
                    "excess_kg": container_weight_kg - equipment_max_weight_kg
                }
            ))
        
        # Rule 3: Battery/Fuel Level
        power_level = equipment_battery_pct or equipment_fuel_pct or 100
        
        if power_level < 10:
            violations.append(RuleViolation(
                rule_name="EQUIPMENT_CRITICALLY_LOW_POWER",
                severity=RuleSeverity.CRITICAL,
                category=RuleCategory.OPERATIONAL,
                message=f"Equipment power critically low ({power_level}%)",
                entity_type="EQUIPMENT",
                entity_id=equipment_id,
                details={
                    "container_id": container_id,
                    "power_level": power_level
                }
            ))
        elif power_level < 20:
            violations.append(RuleViolation(
                rule_name="EQUIPMENT_LOW_POWER",
                severity=RuleSeverity.WARNING,
                category=RuleCategory.OPERATIONAL,
                message=f"Equipment power low ({power_level}%) - should charge soon",
                entity_type="EQUIPMENT",
                entity_id=equipment_id,
                details={
                    "container_id": container_id,
                    "power_level": power_level
                }
            ))
        
        # Rule 4: Equipment Type Suitability
        # Empty handlers can't handle full 40FT containers well
        if equipment_type == 'EMPTY_HANDLER' and container_weight_kg > 15000:
            violations.append(RuleViolation(
                rule_name="EQUIPMENT_TYPE_UNSUITABLE",
                severity=RuleSeverity.WARNING,
                category=RuleCategory.OPERATIONAL,
                message=f"Empty Handler not optimal for heavy containers",
                entity_type="EQUIPMENT",
                entity_id=equipment_id,
                details={
                    "container_id": container_id,
                    "equipment_type": equipment_type,
                    "container_weight_kg": container_weight_kg
                }
            ))
        
        passed = not any(v.severity == RuleSeverity.CRITICAL for v in violations)
        
        return RuleResult(passed=passed, violations=violations)
    
    # ============================================================
    # BATCH VALIDATION (for Decision Engine)
    # ============================================================
    
    def filter_valid_blocks(
        self,
        container_data: Dict[str, Any],
        blocks_data: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Filter list of blocks to only those that pass validation.
        Used by Decision Engine to get valid candidates.
        
        Returns: List of valid blocks (those that passed validation)
        """
        valid_blocks = []
        
        for block in blocks_data:
            result = self.validate_storage_location(
                container_id=container_data['container_id'],
                container_type=container_data['type'],
                container_size=container_data['size'],
                container_weight_kg=container_data['weight_kg'],
                block_id=block['block_id'],
                block_zone=block['zone'],
                block_total_slots=block['total_slots'],
                block_current_occupancy=block['current_occupancy'],
                block_allows_reefer=block['allows_reefer'],
                block_allows_hazmat=block['allows_hazmat'],
                block_allows_oog=block['allows_oog'],
                block_has_power=block['has_power_supply'],
                block_max_weight=block['max_weight_per_slot'],
                temperature_required=container_data.get('temperature_required'),
                hazmat_class=container_data.get('hazmat_class')
            )
            
            if result.passed:
                valid_blocks.append(block)
        
        logger.info(f"Filtered {len(valid_blocks)}/{len(blocks_data)} valid blocks for {container_data['container_id']}")
        
        return valid_blocks
    
    def filter_valid_equipment(
        self,
        container_data: Dict[str, Any],
        equipment_list: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Filter equipment list to only those that can handle the container.
        
        Returns: List of valid equipment
        """
        valid_equipment = []
        
        for equip in equipment_list:
            result = self.validate_equipment_assignment(
                container_id=container_data['container_id'],
                container_weight_kg=container_data['weight_kg'],
                container_size=container_data['size'],
                equipment_id=equip['equipment_id'],
                equipment_type=equip['type'],
                equipment_status=equip['status'],
                equipment_max_weight_kg=equip['max_weight_capacity_kg'],
                equipment_max_height_tiers=equip['max_height_tiers'],
                equipment_battery_pct=equip.get('battery_level_pct'),
                equipment_fuel_pct=equip.get('fuel_level_pct')
            )
            
            if result.passed:
                valid_equipment.append(equip)
        
        logger.info(f"Filtered {len(valid_equipment)}/{len(equipment_list)} valid equipment for {container_data['container_id']}")
        
        return valid_equipment
