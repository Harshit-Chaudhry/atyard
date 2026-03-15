"""
ATYard ML Service - Model Trainer
Trains Random Forest models for dwell time and move time prediction
"""

import os
import logging
import joblib
import numpy as np
from datetime import datetime
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from typing import Tuple, Dict

from services.ml_service.training_data_generator import TrainingDataGenerator

logger = logging.getLogger(__name__)


class ModelTrainer:
    """
    Trains and evaluates ML models.
    Uses Random Forest Regressor (good balance of accuracy and speed).
    """
    
    def __init__(self, model_dir: str = "models"):
        self.model_dir = model_dir
        os.makedirs(model_dir, exist_ok=True)
        
        # Model hyperparameters (tuned for container terminal data)
        self.dwell_model_params = {
            'n_estimators': 100,
            'max_depth': 15,
            'min_samples_split': 10,
            'min_samples_leaf': 5,
            'random_state': 42,
            'n_jobs': -1,  # Use all CPU cores
        }
        
        self.move_model_params = {
            'n_estimators': 80,
            'max_depth': 12,
            'min_samples_split': 8,
            'min_samples_leaf': 4,
            'random_state': 42,
            'n_jobs': -1,
        }
    
    # ============================================================
    # TRAIN DWELL TIME MODEL
    # ============================================================
    
    def train_dwell_model(
        self,
        n_samples: int = 10000,
        test_size: float = 0.2
    ) -> Dict[str, float]:
        """
        Train dwell time prediction model.
        
        Args:
            n_samples: Number of training samples to generate
            test_size: Fraction of data for testing
            
        Returns:
            Dictionary of evaluation metrics
        """
        logger.info("=" * 60)
        logger.info("TRAINING DWELL TIME MODEL")
        logger.info("=" * 60)
        
        # Generate training data
        generator = TrainingDataGenerator()
        X, y = generator.generate_dwell_training_data(n_samples=n_samples)
        
        # Split train/test
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42
        )
        
        logger.info(f"Training set: {len(X_train)} samples")
        logger.info(f"Test set: {len(X_test)} samples")
        
        # Train model
        logger.info("Training Random Forest...")
        model = RandomForestRegressor(**self.dwell_model_params)
        model.fit(X_train, y_train)
        
        # Evaluate
        metrics = self._evaluate_model(model, X_test, y_test, "Dwell Time")
        
        # Save model
        model_path = os.path.join(self.model_dir, "dwell_time_model.pkl")
        joblib.dump(model, model_path)
        logger.info(f"Model saved to {model_path}")
        
        # Save metadata
        metadata = {
            'model_type': 'dwell_time',
            'algorithm': 'RandomForestRegressor',
            'n_features': X.shape[1],
            'n_training_samples': len(X_train),
            'trained_at': datetime.utcnow().isoformat(),
            'metrics': metrics,
            'hyperparameters': self.dwell_model_params,
        }
        
        metadata_path = os.path.join(self.model_dir, "dwell_time_metadata.pkl")
        joblib.dump(metadata, metadata_path)
        
        return metrics
    
    # ============================================================
    # TRAIN MOVE TIME MODEL
    # ============================================================
    
    def train_move_model(
        self,
        n_samples: int = 10000,
        test_size: float = 0.2
    ) -> Dict[str, float]:
        """
        Train move time prediction model.
        
        Args:
            n_samples: Number of training samples to generate
            test_size: Fraction of data for testing
            
        Returns:
            Dictionary of evaluation metrics
        """
        logger.info("=" * 60)
        logger.info("TRAINING MOVE TIME MODEL")
        logger.info("=" * 60)
        
        # Generate training data
        generator = TrainingDataGenerator()
        X, y = generator.generate_move_training_data(n_samples=n_samples)
        
        # Split train/test
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42
        )
        
        logger.info(f"Training set: {len(X_train)} samples")
        logger.info(f"Test set: {len(X_test)} samples")
        
        # Train model
        logger.info("Training Random Forest...")
        model = RandomForestRegressor(**self.move_model_params)
        model.fit(X_train, y_train)
        
        # Evaluate
        metrics = self._evaluate_model(model, X_test, y_test, "Move Time")
        
        # Save model
        model_path = os.path.join(self.model_dir, "move_time_model.pkl")
        joblib.dump(model, model_path)
        logger.info(f"Model saved to {model_path}")
        
        # Save metadata
        metadata = {
            'model_type': 'move_time',
            'algorithm': 'RandomForestRegressor',
            'n_features': X.shape[1],
            'n_training_samples': len(X_train),
            'trained_at': datetime.utcnow().isoformat(),
            'metrics': metrics,
            'hyperparameters': self.move_model_params,
        }
        
        metadata_path = os.path.join(self.model_dir, "move_time_metadata.pkl")
        joblib.dump(metadata, metadata_path)
        
        return metrics
    
    # ============================================================
    # EVALUATION
    # ============================================================
    
    def _evaluate_model(
        self,
        model,
        X_test: np.ndarray,
        y_test: np.ndarray,
        name: str
    ) -> Dict[str, float]:
        """Evaluate model and log metrics"""
        
        # Make predictions
        y_pred = model.predict(X_test)
        
        # Calculate metrics
        mae = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        r2 = r2_score(y_test, y_pred)
        
        # Calculate accuracy (within ±20% of actual)
        errors = np.abs(y_test - y_pred)
        relative_errors = errors / y_test
        accuracy_20pct = (relative_errors <= 0.20).mean() * 100
        
        logger.info(f"\n{name} Model Evaluation:")
        logger.info(f"  Mean Absolute Error (MAE):  {mae:.2f}")
        logger.info(f"  Root Mean Squared Error:    {rmse:.2f}")
        logger.info(f"  R² Score:                   {r2:.4f}")
        logger.info(f"  Accuracy (±20%):            {accuracy_20pct:.1f}%")
        logger.info("")
        
        return {
            'mae': mae,
            'rmse': rmse,
            'r2': r2,
            'accuracy_20pct': accuracy_20pct,
        }
    
    # ============================================================
    # TRAIN BOTH MODELS
    # ============================================================
    
    def train_all_models(self, n_samples: int = 10000):
        """Train both dwell time and move time models"""
        logger.info("Training all ML models...")
        logger.info(f"Generating {n_samples} samples per model")
        logger.info("")
        
        # Train dwell time model
        dwell_metrics = self.train_dwell_model(n_samples=n_samples)
        
        logger.info("")
        
        # Train move time model
        move_metrics = self.train_move_model(n_samples=n_samples)
        
        logger.info("=" * 60)
        logger.info("ALL MODELS TRAINED SUCCESSFULLY")
        logger.info("=" * 60)
        logger.info("")
        logger.info("Summary:")
        logger.info(f"  Dwell Time Model - MAE: {dwell_metrics['mae']:.2f}h, R²: {dwell_metrics['r2']:.3f}")
        logger.info(f"  Move Time Model  - MAE: {move_metrics['mae']:.2f}min, R²: {move_metrics['r2']:.3f}")
        logger.info("")
        logger.info(f"Models saved to: {self.model_dir}/")
        logger.info("")
        
        return {
            'dwell_time': dwell_metrics,
            'move_time': move_metrics,
        }


# ============================================================
# CLI FOR TRAINING
# ============================================================

if __name__ == "__main__":
    import sys
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    n_samples = 10000
    if len(sys.argv) > 1:
        n_samples = int(sys.argv[1])
    
    trainer = ModelTrainer(model_dir="models")
    trainer.train_all_models(n_samples=n_samples)
