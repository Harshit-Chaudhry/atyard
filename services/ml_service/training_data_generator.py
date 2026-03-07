"""
ATYard ML Service - Training Data Generator
Generates synthetic training data for dwell time and move time models
"""

import random
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
import logging

logger = logging.getLogger(__name__)


class TrainingDataGenerator:
    """
    Generates realistic synthetic training data.
    
    In production, this would come from actual historical data.
    For Phase 4, we generate realistic synthetic data based on
    domain knowledge of container terminal operations.
    """
    
    def __init__(self, seed: int = 42):
        random.seed(seed)
        np.random.seed(seed)
        
        self.container_sizes = ['20FT', '40FT', '45FT']
        self.container_types = ['DRY', 'REEFER', 'HAZMAT', 'OOG']
        self.destinations = ['IMPORT', 'EXPORT', 'TRANSHIP', 'EMPTY']
        self.equipment_types = ['RTG', 'REACH_STACKER', 'EMPTY_HANDLER']
    
    # ============================================================
    # DWELL TIME TRAINING DATA
    # ============================================================
    
    def generate_dwell_training_data(self, n_samples: int = 10000) -> Tuple[np.ndarray, np.ndarray]:
        """
        Generate training data for dwell time prediction.
        
        Returns:
            X: Feature matrix (n_samples, 19 features)
            y: Target dwell times in hours (n_samples,)
        """
        logger.info(f"Generating {n_samples} dwell time training samples...")
        
        X = []
        y = []
        
        for _ in range(n_samples):
            # Random container attributes
            size = random.choice(self.container_sizes)
            container_type = random.choice(self.container_types)
            destination = random.choice(self.destinations)
            priority = random.choices([1, 2, 3], weights=[0.1, 0.7, 0.2])[0]
            
            # Weight based on size
            if size == '20FT':
                weight = random.randint(5000, 22000)
            elif size == '40FT':
                weight = random.randint(10000, 30000)
            else:
                weight = random.randint(12000, 32000)
            
            # Random timestamp
            days_back = random.randint(0, 365)
            timestamp = datetime.utcnow() - timedelta(days=days_back)
            
            # Yard occupancy
            yard_occupancy = random.uniform(0.3, 0.95)
            
            # Has vessel (30% chance)
            has_vessel = random.random() < 0.3
            
            # Extract features
            features = self._extract_dwell_features_array(
                size, container_type, weight, priority, destination,
                timestamp, yard_occupancy, has_vessel
            )
            
            # Calculate realistic dwell time based on features
            dwell_time = self._calculate_realistic_dwell(
                container_type, destination, priority, timestamp, yard_occupancy
            )
            
            X.append(features)
            y.append(dwell_time)
        
        logger.info(f"Generated {n_samples} samples. Mean dwell: {np.mean(y):.2f}h")
        return np.array(X), np.array(y)
    
    def _extract_dwell_features_array(
        self, size, container_type, weight, priority, destination,
        timestamp, yard_occupancy, has_vessel
    ) -> List[float]:
        """Extract features as array (matches FeatureExtractor order)"""
        features = []
        
        # Size (one-hot)
        features.extend([
            1.0 if size == '20FT' else 0.0,
            1.0 if size == '40FT' else 0.0,
            1.0 if size == '45FT' else 0.0,
        ])
        
        # Type (one-hot)
        features.extend([
            1.0 if container_type == 'DRY' else 0.0,
            1.0 if container_type == 'REEFER' else 0.0,
            1.0 if container_type == 'HAZMAT' else 0.0,
            1.0 if container_type == 'OOG' else 0.0,
        ])
        
        # Weight (normalized)
        features.append(min(weight / 45000.0, 1.0))
        
        # Priority
        features.append(float(priority))
        
        # Destination (one-hot)
        features.extend([
            1.0 if destination == 'IMPORT' else 0.0,
            1.0 if destination == 'EXPORT' else 0.0,
            1.0 if destination == 'TRANSHIP' else 0.0,
        ])
        
        # Temporal
        features.extend([
            float(timestamp.weekday()),
            float(timestamp.hour),
            1.0 if timestamp.weekday() >= 5 else 0.0,
        ])
        
        # Historical averages
        avg_by_type = {'DRY': 48, 'REEFER': 36, 'HAZMAT': 72, 'OOG': 96}.get(container_type, 48)
        avg_by_dest = {'IMPORT': 52, 'EXPORT': 38, 'TRANSHIP': 24, 'EMPTY': 120}.get(destination, 48)
        features.extend([avg_by_type, avg_by_dest])
        
        # Yard state
        features.append(yard_occupancy)
        
        # Has vessel
        features.append(1.0 if has_vessel else 0.0)
        
        return features
    
    def _calculate_realistic_dwell(
        self, container_type, destination, priority, timestamp, yard_occupancy
    ) -> float:
        """Calculate realistic dwell time with some randomness"""
        
        # Base dwell by type
        base_dwell = {
            'DRY': 48.0,
            'REEFER': 36.0,
            'HAZMAT': 72.0,
            'OOG': 96.0,
        }.get(container_type, 48.0)
        
        # Adjust by destination
        dest_multiplier = {
            'IMPORT': 1.1,
            'EXPORT': 0.8,
            'TRANSHIP': 0.5,
            'EMPTY': 2.5,
        }.get(destination, 1.0)
        
        dwell = base_dwell * dest_multiplier
        
        # Priority adjustment (urgent containers leave faster)
        if priority == 1:
            dwell *= 0.7
        elif priority == 3:
            dwell *= 1.2
        
        # Weekend effect (containers stay longer)
        if timestamp.weekday() >= 5:
            dwell *= 1.15
        
        # High occupancy causes delays
        if yard_occupancy > 0.85:
            dwell *= 1.1
        
        # Add realistic noise (±15%)
        noise = np.random.normal(0, 0.15)
        dwell *= (1 + noise)
        
        # Clamp to reasonable range (2 hours to 720 hours = 30 days)
        return max(2.0, min(720.0, dwell))
    
    # ============================================================
    # MOVE TIME TRAINING DATA
    # ============================================================
    
    def generate_move_training_data(self, n_samples: int = 10000) -> Tuple[np.ndarray, np.ndarray]:
        """
        Generate training data for move time prediction.
        
        Returns:
            X: Feature matrix (n_samples, 12 features)
            y: Target move times in minutes (n_samples,)
        """
        logger.info(f"Generating {n_samples} move time training samples...")
        
        X = []
        y = []
        
        for _ in range(n_samples):
            # Random container
            size = random.choice(self.container_sizes)
            if size == '20FT':
                weight = random.randint(5000, 22000)
            else:
                weight = random.randint(10000, 32000)
            
            # Distance (50m to 1000m)
            distance = random.uniform(50, 1000)
            
            # Equipment
            equipment_type = random.choice(self.equipment_types)
            equip_at_from = random.random() < 0.3
            
            # Yard congestion
            congestion = random.uniform(0.2, 0.9)
            
            # Same zone?
            same_zone = random.random() < 0.4
            
            # From gate?
            from_gate = random.random() < 0.25
            
            # Extract features
            features = self._extract_move_features_array(
                size, weight, distance, equipment_type,
                equip_at_from, congestion, same_zone, from_gate
            )
            
            # Calculate realistic move time
            move_time = self._calculate_realistic_move_time(
                size, weight, distance, equipment_type,
                equip_at_from, congestion, same_zone
            )
            
            X.append(features)
            y.append(move_time)
        
        logger.info(f"Generated {n_samples} samples. Mean move time: {np.mean(y):.2f}min")
        return np.array(X), np.array(y)
    
    def _extract_move_features_array(
        self, size, weight, distance, equipment_type,
        equip_at_from, congestion, same_zone, from_gate
    ) -> List[float]:
        """Extract features as array"""
        features = []
        
        # Size (one-hot)
        features.extend([
            1.0 if size == '20FT' else 0.0,
            1.0 if size == '40FT' else 0.0,
            1.0 if size == '45FT' else 0.0,
        ])
        
        # Weight (normalized)
        features.append(min(weight / 45000.0, 1.0))
        
        # Distance (normalized)
        features.append(min(distance / 1000.0, 1.0))
        
        # Equipment type (one-hot)
        features.extend([
            1.0 if equipment_type == 'RTG' else 0.0,
            1.0 if equipment_type == 'REACH_STACKER' else 0.0,
            1.0 if equipment_type == 'EMPTY_HANDLER' else 0.0,
        ])
        
        # Other features
        features.append(1.0 if equip_at_from else 0.0)
        features.append(congestion)
        features.append(1.0 if same_zone else 0.0)
        features.append(1.0 if from_gate else 0.0)
        
        return features
    
    def _calculate_realistic_move_time(
        self, size, weight, distance, equipment_type,
        equip_at_from, congestion, same_zone
    ) -> float:
        """Calculate realistic move time in minutes"""
        
        # Base time by equipment
        base_time = {
            'RTG': 8.0,
            'REACH_STACKER': 6.0,
            'EMPTY_HANDLER': 5.0,
        }.get(equipment_type, 7.0)
        
        # Distance component (meters to minutes)
        # Assume average speed of 10 km/h = 167 m/min
        travel_time = distance / 167.0
        
        move_time = base_time + travel_time
        
        # Size adjustment (bigger = slower)
        if size == '45FT':
            move_time *= 1.15
        elif size == '20FT':
            move_time *= 0.9
        
        # Weight adjustment (heavier = slower)
        if weight > 30000:
            move_time *= 1.1
        
        # Equipment already at location = faster
        if equip_at_from:
            move_time *= 0.85
        
        # Same zone = faster
        if same_zone:
            move_time *= 0.9
        
        # Congestion slows everything
        if congestion > 0.7:
            move_time *= (1 + (congestion - 0.7) * 0.5)
        
        # Add noise (±10%)
        noise = np.random.normal(0, 0.10)
        move_time *= (1 + noise)
        
        # Clamp to reasonable range (2 minutes to 45 minutes)
        return max(2.0, min(45.0, move_time))
