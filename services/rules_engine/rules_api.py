"""
ATYard Rules Engine API
Validates business rules and constraints (Port 8003)
"""

import logging
from typing import Optional, List
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from services.rules_engine.rules_engine import RulesEngine, RuleSeverity
from config.settings import settings

logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="ATYard Rules Engine API",
    description="Validates business rules, safety constraints, and operational policies",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global rules engine
rules_engine = None


# ============================================================
# REQUEST MODELS
# ============================================================

class StorageValidationRequest(BaseModel):
    """Request to validate storage location"""
    container_id: str = Field(..., example="MAEU123456")
    container_type: str = Field(..., example="DRY")
    container_size: str = Field(..., example="40FT")
    container_weight_kg: int = Field(..., example=25000, gt=0)
    temperature_required: Optional[int] = Field(None, example=-18)
    hazmat_class: Optional[str] = Field(None, example="CLASS_3")
    
    block_id: str = Field(..., example="BLOCK_A1")
    block_zone: str = Field(..., example="IMPORT")
    block_total_slots: int = Field(..., example=100, gt=0)
    block_current_occupancy: int = Field(..., example=75, ge=0)
    block_allows_reefer: bool = Field(..., example=False)
    block_allows_hazmat: bool = Field(..., example=False)
    block_allows_oog: bool = Field(..., example=False)
    block_has_power: bool = Field(..., example=False)
    block_max_weight: int = Field(..., example=45000, gt=0)


class EquipmentValidationRequest(BaseModel):
    """Request to validate equipment assignment"""
    container_id: str = Field(..., example="MAEU123456")
    container_weight_kg: int = Field(..., example=25000, gt=0)
    container_size: str = Field(..., example="40FT")
    
    equipment_id: str = Field(..., example="RTG_01")
    equipment_type: str = Field(..., example="RTG")
    equipment_status: str = Field(..., example="IDLE")
    equipment_max_weight_kg: int = Field(..., example=45000, gt=0)
    equipment_max_height_tiers: int = Field(..., example=5, gt=0)
    equipment_battery_pct: Optional[int] = Field(None, example=85, ge=0, le=100)
    equipment_fuel_pct: Optional[int] = Field(None, example=90, ge=0, le=100)


class BlockInfo(BaseModel):
    """Block information for batch validation"""
    block_id: str
    zone: str
    total_slots: int
    current_occupancy: int
    allows_reefer: bool
    allows_hazmat: bool
    allows_oog: bool
    has_power_supply: bool
    max_weight_per_slot: int


class ContainerInfo(BaseModel):
    """Container information for batch validation"""
    container_id: str
    type: str
    size: str
    weight_kg: int
    temperature_required: Optional[int] = None
    hazmat_class: Optional[str] = None


class BatchBlockValidationRequest(BaseModel):
    """Request to filter valid blocks from a list"""
    container: ContainerInfo
    blocks: List[BlockInfo]


# ============================================================
# STARTUP
# ============================================================

@app.on_event("startup")
async def startup():
    """Initialize rules engine"""
    global rules_engine
    logger.info("Rules Engine API starting...")
    
    rules_engine = RulesEngine()
    
    logger.info("Rules Engine API ready!")


# ============================================================
# HEALTH
# ============================================================

@app.get("/health", tags=["Health"])
async def health():
    return {
        "status": "healthy",
        "rules_engine_loaded": rules_engine is not None
    }


# ============================================================
# VALIDATION ENDPOINTS
# ============================================================

@app.post("/api/v1/validate/storage", tags=["Validation"])
async def validate_storage(request: StorageValidationRequest):
    """
    Validate if a container can be stored in a specific block.
    
    Checks:
    - Hazmat segregation
    - Reefer power requirements
    - Weight limits
    - Block capacity
    - OOG storage rules
    - Zone matching
    
    Returns validation result with all violations.
    """
    if not rules_engine:
        raise HTTPException(status_code=503, detail="Rules engine not initialized")
    
    result = rules_engine.validate_storage_location(
        container_id=request.container_id,
        container_type=request.container_type,
        container_size=request.container_size,
        container_weight_kg=request.container_weight_kg,
        block_id=request.block_id,
        block_zone=request.block_zone,
        block_total_slots=request.block_total_slots,
        block_current_occupancy=request.block_current_occupancy,
        block_allows_reefer=request.block_allows_reefer,
        block_allows_hazmat=request.block_allows_hazmat,
        block_allows_oog=request.block_allows_oog,
        block_has_power=request.block_has_power,
        block_max_weight=request.block_max_weight,
        temperature_required=request.temperature_required,
        hazmat_class=request.hazmat_class
    )
    
    return {
        "passed": result.passed,
        "has_critical_violations": result.has_critical_violations(),
        "has_warnings": result.has_warnings(),
        "violation_count": len(result.violations),
        "violations": [
            {
                "rule_name": v.rule_name,
                "severity": v.severity.value,
                "category": v.category.value,
                "message": v.message,
                "details": v.details
            }
            for v in result.violations
        ]
    }


@app.post("/api/v1/validate/equipment", tags=["Validation"])
async def validate_equipment(request: EquipmentValidationRequest):
    """
    Validate if equipment can be assigned to move a container.
    
    Checks:
    - Equipment availability
    - Weight capacity
    - Battery/fuel level
    - Equipment type suitability
    
    Returns validation result.
    """
    if not rules_engine:
        raise HTTPException(status_code=503, detail="Rules engine not initialized")
    
    result = rules_engine.validate_equipment_assignment(
        container_id=request.container_id,
        container_weight_kg=request.container_weight_kg,
        container_size=request.container_size,
        equipment_id=request.equipment_id,
        equipment_type=request.equipment_type,
        equipment_status=request.equipment_status,
        equipment_max_weight_kg=request.equipment_max_weight_kg,
        equipment_max_height_tiers=request.equipment_max_height_tiers,
        equipment_battery_pct=request.equipment_battery_pct,
        equipment_fuel_pct=request.equipment_fuel_pct
    )
    
    return {
        "passed": result.passed,
        "has_critical_violations": result.has_critical_violations(),
        "has_warnings": result.has_warnings(),
        "violation_count": len(result.violations),
        "violations": [
            {
                "rule_name": v.rule_name,
                "severity": v.severity.value,
                "category": v.category.value,
                "message": v.message,
                "details": v.details
            }
            for v in result.violations
        ]
    }


@app.post("/api/v1/filter/valid-blocks", tags=["Filtering"])
async def filter_valid_blocks(request: BatchBlockValidationRequest):
    """
    Filter a list of blocks to only those that pass validation.
    
    Used by Decision Engine to get valid storage candidates.
    Returns only blocks where the container can be stored.
    """
    if not rules_engine:
        raise HTTPException(status_code=503, detail="Rules engine not initialized")
    
    # Convert request models to dicts
    container_data = request.container.model_dump()
    blocks_data = [b.model_dump() for b in request.blocks]
    
    # Filter valid blocks
    valid_blocks = rules_engine.filter_valid_blocks(
        container_data=container_data,
        blocks_data=blocks_data
    )
    
    return {
        "total_blocks": len(blocks_data),
        "valid_blocks": len(valid_blocks),
        "filtered_out": len(blocks_data) - len(valid_blocks),
        "blocks": valid_blocks
    }


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    import uvicorn
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    uvicorn.run(
        "rules_api:app",
        host=settings.api_host,
        port=8003,  # Rules Engine runs on port 8003
        reload=False,
        log_level="info"
    )
