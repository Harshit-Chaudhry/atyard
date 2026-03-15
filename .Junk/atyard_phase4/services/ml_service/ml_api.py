"""
ATYard ML Service - Prediction API
FastAPI endpoints for ML predictions (Port 8002)
"""

import logging
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from services.ml_service.prediction_service import MLPredictionService
from config.settings import settings

logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="ATYard ML Prediction API",
    description="Machine Learning predictions for dwell time and move time",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global ML service (loaded once on startup)
ml_service = None


# ============================================================
# REQUEST MODELS
# ============================================================

class DwellPredictionRequest(BaseModel):
    """Request for dwell time prediction"""
    container_id: str = Field(..., example="MAEU123456")
    size: str = Field(..., example="40FT")
    type: str = Field(..., example="DRY")
    weight_kg: int = Field(..., example=25000, gt=0)
    priority: int = Field(..., example=2, ge=1, le=3)
    destination_type: str = Field(..., example="IMPORT")
    cargo_type: Optional[str] = Field(None, example="ELECTRONICS")
    vessel_name: Optional[str] = Field(None)
    yard_occupancy_pct: float = Field(0.0, ge=0.0, le=100.0)


class MovePredictionRequest(BaseModel):
    """Request for move time prediction"""
    container_size: str = Field(..., example="40FT")
    container_weight_kg: int = Field(..., example=25000, gt=0)
    from_location: str = Field(..., example="GATE")
    to_location: str = Field(..., example="BLOCK_A1")
    distance_m: float = Field(..., example=300.0, gt=0)
    equipment_type: str = Field(..., example="RTG")
    equipment_location: Optional[str] = Field(None, example="BLOCK_A2")
    yard_congestion_pct: float = Field(0.0, ge=0.0, le=100.0)


# ============================================================
# STARTUP
# ============================================================

@app.on_event("startup")
async def startup():
    """Load ML models on startup"""
    global ml_service
    logger.info("ML Prediction API starting...")
    
    ml_service = MLPredictionService(model_dir="models")
    
    model_info = ml_service.get_model_info()
    if model_info['dwell_model']['loaded']:
        logger.info("✓ Dwell time model loaded")
    else:
        logger.warning("⚠ Dwell time model not loaded - run training first!")
    
    if model_info['move_model']['loaded']:
        logger.info("✓ Move time model loaded")
    else:
        logger.warning("⚠ Move time model not loaded - run training first!")
    
    logger.info("ML Prediction API ready!")


# ============================================================
# HEALTH
# ============================================================

@app.get("/health", tags=["Health"])
async def health():
    model_info = ml_service.get_model_info() if ml_service else {}
    return {
        "status": "healthy",
        "dwell_model_loaded": model_info.get('dwell_model', {}).get('loaded', False),
        "move_model_loaded": model_info.get('move_model', {}).get('loaded', False),
    }


@app.get("/api/v1/models/info", tags=["Models"])
async def models_info():
    """Get information about loaded models"""
    if not ml_service:
        raise HTTPException(status_code=503, detail="ML service not initialized")
    
    return ml_service.get_model_info()


# ============================================================
# PREDICTIONS
# ============================================================

@app.post("/api/v1/predict/dwell-time", tags=["Predictions"])
async def predict_dwell_time(request: DwellPredictionRequest):
    """
    Predict how long a container will stay in the yard (in hours).
    
    Example:
    ```
    {
      "container_id": "MAEU123456",
      "size": "40FT",
      "type": "DRY",
      "weight_kg": 25000,
      "priority": 2,
      "destination_type": "IMPORT",
      "yard_occupancy_pct": 75.0
    }
    ```
    
    Returns:
    ```
    {
      "predicted_dwell_hrs": 48.5,
      "confidence": 0.87,
      "prediction_timestamp": "2026-02-15T..."
    }
    ```
    """
    if not ml_service:
        raise HTTPException(status_code=503, detail="ML service not initialized")
    
    prediction = ml_service.predict_dwell_time(
        container_id=request.container_id,
        size=request.size,
        container_type=request.type,
        weight_kg=request.weight_kg,
        priority=request.priority,
        destination_type=request.destination_type,
        cargo_type=request.cargo_type,
        vessel_name=request.vessel_name,
        yard_occupancy_pct=request.yard_occupancy_pct
    )
    
    return prediction


@app.post("/api/v1/predict/move-time", tags=["Predictions"])
async def predict_move_time(request: MovePredictionRequest):
    """
    Predict how long it will take to move a container (in minutes).
    
    Example:
    ```
    {
      "container_size": "40FT",
      "container_weight_kg": 25000,
      "from_location": "GATE",
      "to_location": "BLOCK_A1",
      "distance_m": 300.0,
      "equipment_type": "RTG",
      "yard_congestion_pct": 60.0
    }
    ```
    
    Returns:
    ```
    {
      "predicted_move_min": 8.5,
      "confidence": 0.92,
      "prediction_timestamp": "2026-02-15T..."
    }
    ```
    """
    if not ml_service:
        raise HTTPException(status_code=503, detail="ML service not initialized")
    
    prediction = ml_service.predict_move_time(
        container_size=request.container_size,
        container_weight_kg=request.container_weight_kg,
        from_location=request.from_location,
        to_location=request.to_location,
        distance_m=request.distance_m,
        equipment_type=request.equipment_type,
        equipment_location=request.equipment_location,
        yard_congestion_pct=request.yard_congestion_pct
    )
    
    return prediction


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
        "ml_api:app",
        host=settings.api_host,
        port=8002,  # ML service runs on port 8002
        reload=False,
        log_level="info"
    )
