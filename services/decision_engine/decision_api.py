"""
ATYard Decision Engine API
Makes optimal storage location decisions (Port 8004)
"""

import logging
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from fastapi import FastAPI, HTTPException, status

from services.decision_engine.decision_engine import DecisionEngine
from config.settings import settings

logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="ATYard Decision Engine API",
    description="Makes optimal storage location decisions using AI",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global decision engine
decision_engine = None


# ============================================================
# REQUEST MODELS
# ============================================================

class StorageDecisionRequest(BaseModel):
    """Request for storage location decision"""
    container_id: str = Field(..., example="MAEU123456")
    size: str = Field(..., example="40FT")
    type: str = Field(..., example="DRY")
    weight_kg: int = Field(..., example=25000, gt=0)
    priority: int = Field(..., example=2, ge=1, le=3)
    destination_type: str = Field(..., example="IMPORT")
    cargo_type: Optional[str] = Field(None, example="ELECTRONICS")
    temperature_required: Optional[int] = Field(None, example=-18)
    hazmat_class: Optional[str] = Field(None, example="CLASS_3")
    vessel_name: Optional[str] = Field(None)


# ============================================================
# STARTUP
# ============================================================

@app.on_event("startup")
async def startup():
    """Initialize decision engine"""
    global decision_engine
    logger.info("Decision Engine API starting...")
    
    decision_engine = DecisionEngine(
        twin_api_url="http://localhost:8001",
        rules_api_url="http://localhost:8003",
        ml_api_url="http://localhost:8002"
    )
    
    logger.info("Decision Engine API ready!")


# ============================================================
# HEALTH
# ============================================================

@app.get("/health", tags=["Health"])
async def health():
    return {
        "status": "healthy",
        "decision_engine_loaded": decision_engine is not None,
        "dependencies": {
            "digital_twin": "http://localhost:8001",
            "rules_engine": "http://localhost:8003",
            "ml_service": "http://localhost:8002"
        }
    }


# ============================================================
# DECISION ENDPOINT
# ============================================================

@app.post("/api/v1/decide/storage-location", tags=["Decisions"])
async def decide_storage_location(request: StorageDecisionRequest):
    """
    Make optimal storage location decision for a container.
    
    This is the **main endpoint** that orchestrates everything:
    1. Queries Digital Twin for available blocks
    2. Filters through Rules Engine for safety
    3. Gets ML predictions for dwell/move time
    4. Scores all valid options
    5. Returns best choice
    
    Example Request:
    ```json
    {
      "container_id": "MAEU123456",
      "size": "40FT",
      "type": "DRY",
      "weight_kg": 25000,
      "priority": 2,
      "destination_type": "IMPORT",
      "cargo_type": "ELECTRONICS"
    }
    ```
    
    Example Response:
    ```json
    {
      "success": true,
      "container_id": "MAEU123456",
      "selected_block_id": "BLOCK_A1",
      "score": 87.5,
      "predicted_dwell_hrs": 48.2,
      "predicted_move_min": 8.5,
      "reasons": [
        "Medium dwell fits standard zone",
        "Close to gate (280m)",
        "Optimal utilization (65%)"
      ],
      "decision_summary": {
        "total_blocks_available": 20,
        "blocks_passed_rules": 12,
        "blocks_scored": 12
      }
    }
    ```
    """
    if not decision_engine:
        raise HTTPException(status_code=503, detail="Decision engine not initialized")
    
    result = await decision_engine.select_storage_location(
        container_id=request.container_id,
        size=request.size,
        container_type=request.type,
        weight_kg=request.weight_kg,
        priority=request.priority,
        destination_type=request.destination_type,
        cargo_type=request.cargo_type,
        temperature_required=request.temperature_required,
        hazmat_class=request.hazmat_class,
        vessel_name=request.vessel_name
    )
    
    if not result.get('success'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result.get('error', 'Decision making failed')
        )
    
    return result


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
        "decision_api:app",
        host=settings.api_host,
        port=8004,  # Decision Engine runs on port 8004
        reload=False,
        log_level="info"
    )
