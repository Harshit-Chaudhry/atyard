"""
ATYard ML Service - Prediction Service
Loads trained models and makes real-time predictions
"""

import os
import logging
import joblib
import numpy as np
from typing import Optional, Dict, Any
from datetime import datetime

from services.ml_service.feature_engineering import FeatureExtractor

logger = logging.getLogger(__name__)


class MLPredictionService:
    """
    ML Prediction Service
    
    Loads trained models and provides prediction methods.
    Used by the Decision Engine to inform storage location selection.
    """
    
    def __init__(self, model_dir: str = "models"):
        self.model_dir = model_dir
        self.feature_extractor = FeatureExtractor()
        
        # Models (loaded lazily)
        self.dwell_model = None
        self.move_model = None
        self.dwell_metadata = None
        self.move_metadata = None
        
        self._load_models()
    
    def _load_models(self):
        """Load both models from disk"""
        try:
            # Load dwell time model
            dwell_path = os.path.join(self.model_dir, "dwell_time_model.pkl")
            if os.path.exists(dwell_path):
                self.dwell_model = joblib.load(dwell_path)
                logger.info(f"Loaded dwell time model from {dwell_path}")
                
                # Load metadata
                meta_path = os.path.join(self.model_dir, "dwell_time_metadata.pkl")
                if os.path.exists(meta_path):
                    self.dwell_metadata = joblib.load(meta_path)
            else:
                logger.warning(f"Dwell time model not found at {dwell_path}")
            
            # Load move time model
            move_path = os.path.join(self.model_dir, "move_time_model.pkl")
            if os.path.exists(move_path):
                self.move_model = joblib.load(move_path)
                logger.info(f"Loaded move time model from {move_path}")
                
                # Load metadata
                meta_path = os.path.join(self.model_dir, "move_time_metadata.pkl")
                if os.path.exists(meta_path):
                    self.move_metadata = joblib.load(meta_path)
            else:
                logger.warning(f"Move time model not found at {move_path}")
                
        except Exception as e:
            logger.error(f"Error loading models: {e}")
    
    # ============================================================
    # DWELL TIME PREDICTION
    # ============================================================
    
    def predict_dwell_time(
        self,
        container_id: str,
        size: str,
        container_type: str,
        weight_kg: int,
        priority: int,
        destination_type: str,
        cargo_type: Optional[str] = None,
        vessel_name: Optional[str] = None,
        yard_occupancy_pct: float = 0.0
    ) -> Dict[str, Any]:
        """
        Predict how long a container will stay in the yard.
        
        Returns:
            {
                'predicted_dwell_hrs': float,
                'confidence': float,
                'prediction_timestamp': str,
                'model_version': str
            }
        """
        if self.dwell_model is None:
            return {
                'predicted_dwell_hrs': 48.0,  # Fallback default
                'confidence': 0.0,
                'error': 'Model not loaded',
                'prediction_timestamp': datetime.utcnow().isoformat()
            }
        
        try:
            # Extract features
            features = self.feature_extractor.extract_dwell_features(
                container_id=container_id,
                size=size,
                container_type=container_type,
                weight_kg=weight_kg,
                priority=priority,
                destination_type=destination_type,
                cargo_type=cargo_type,
                vessel_name=vessel_name,
                yard_occupancy_pct=yard_occupancy_pct
            )
            
            # Convert to array
            X = np.array([self.feature_extractor.dwell_features_to_array(features)])
            
            # Predict
            prediction = self.dwell_model.predict(X)[0]
            
            # Estimate confidence (based on model's internal variance)
            # For Random Forest, we can use prediction variance across trees
            if hasattr(self.dwell_model, 'estimators_'):
                predictions_per_tree = np.array([tree.predict(X)[0] for tree in self.dwell_model.estimators_])
                std = np.std(predictions_per_tree)
                # Convert std to confidence (0-1 scale)
                confidence = max(0.0, min(1.0, 1.0 - (std / prediction)))
            else:
                confidence = 0.85  # Default confidence
            
            logger.info(
                f"Dwell prediction: {container_id} -> {prediction:.1f}h "
                f"(confidence: {confidence:.2f})"
            )
            
            return {
                'predicted_dwell_hrs': round(prediction, 2),
                'confidence': round(confidence, 2),
                'prediction_timestamp': datetime.utcnow().isoformat(),
                'model_version': self.dwell_metadata.get('trained_at', 'unknown') if self.dwell_metadata else 'unknown',
                'features_used': features
            }
            
        except Exception as e:
            logger.error(f"Dwell prediction error: {e}")
            return {
                'predicted_dwell_hrs': 48.0,
                'confidence': 0.0,
                'error': str(e),
                'prediction_timestamp': datetime.utcnow().isoformat()
            }
    
    # ============================================================
    # MOVE TIME PREDICTION
    # ============================================================
    
    def predict_move_time(
        self,
        container_size: str,
        container_weight_kg: int,
        from_location: str,
        to_location: str,
        distance_m: float,
        equipment_type: str,
        equipment_location: Optional[str] = None,
        yard_congestion_pct: float = 0.0
    ) -> Dict[str, Any]:
        """
        Predict how long it will take to move a container.
        
        Returns:
            {
                'predicted_move_min': float,
                'confidence': float,
                'prediction_timestamp': str
            }
        """
        if self.move_model is None:
            # Fallback: simple calculation
            fallback = 5 + (distance_m / 167.0)  # 5min base + travel at 10km/h
            return {
                'predicted_move_min': round(fallback, 2),
                'confidence': 0.0,
                'error': 'Model not loaded',
                'prediction_timestamp': datetime.utcnow().isoformat()
            }
        
        try:
            # Extract features
            features = self.feature_extractor.extract_move_features(
                container_size=container_size,
                container_weight_kg=container_weight_kg,
                from_location=from_location,
                to_location=to_location,
                distance_m=distance_m,
                equipment_type=equipment_type,
                equipment_location=equipment_location,
                yard_congestion_pct=yard_congestion_pct
            )
            
            # Convert to array
            X = np.array([self.feature_extractor.move_features_to_array(features)])
            
            # Predict
            prediction = self.move_model.predict(X)[0]
            
            # Estimate confidence
            if hasattr(self.move_model, 'estimators_'):
                predictions_per_tree = np.array([tree.predict(X)[0] for tree in self.move_model.estimators_])
                std = np.std(predictions_per_tree)
                confidence = max(0.0, min(1.0, 1.0 - (std / prediction)))
            else:
                confidence = 0.90
            
            logger.debug(
                f"Move prediction: {from_location}->{to_location} -> {prediction:.1f}min "
                f"(confidence: {confidence:.2f})"
            )
            
            return {
                'predicted_move_min': round(prediction, 2),
                'confidence': round(confidence, 2),
                'prediction_timestamp': datetime.utcnow().isoformat(),
                'model_version': self.move_metadata.get('trained_at', 'unknown') if self.move_metadata else 'unknown',
                'features_used': features
            }
            
        except Exception as e:
            logger.error(f"Move prediction error: {e}")
            fallback = 5 + (distance_m / 167.0)
            return {
                'predicted_move_min': round(fallback, 2),
                'confidence': 0.0,
                'error': str(e),
                'prediction_timestamp': datetime.utcnow().isoformat()
            }
    
    # ============================================================
    # MODEL INFO
    # ============================================================
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about loaded models"""
        return {
            'dwell_model': {
                'loaded': self.dwell_model is not None,
                'metadata': self.dwell_metadata if self.dwell_metadata else {},
            },
            'move_model': {
                'loaded': self.move_model is not None,
                'metadata': self.move_metadata if self.move_metadata else {},
            }
        }
