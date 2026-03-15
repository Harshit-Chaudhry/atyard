"""
ATYard ML Service - Feature Engineering
Extracts features from containers and yard state for ML predictions
"""

import logging
from datetime import datetime
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)


class FeatureExtractor:
    """
    Extracts features for ML models from container and yard data.
    
    Features for Dwell Time Prediction (15 features):
    - Container attributes: size, type, weight, priority
    - Temporal: day of week, hour, month
    - Destination: import/export/tranship
    - Historical: average dwell by type/destination
    - Yard state: current occupancy
    
    Features for Move Time Prediction (12 features):
    - Container: size, weight
    - Locations: from/to block, distances
    - Equipment: type, current location
    - Yard state: congestion level
    """
    
    def __init__(self):
        # Historical averages (would come from database in production)
        self.avg_dwell_by_type = {
            'DRY': 48.0,
            'REEFER': 36.0,
            'HAZMAT': 72.0,
            'OOG': 96.0,
            'TANK': 60.0,
            'FLAT_RACK': 84.0,
        }
        
        self.avg_dwell_by_destination = {
            'IMPORT': 52.0,
            'EXPORT': 38.0,
            'TRANSHIP': 24.0,
            'EMPTY': 120.0,
        }
    
    # ============================================================
    # DWELL TIME FEATURES
    # ============================================================
    
    def extract_dwell_features(
        self,
        container_id: str,
        size: str,
        container_type: str,
        weight_kg: int,
        priority: int,
        destination_type: str,
        cargo_type: Optional[str] = None,
        vessel_name: Optional[str] = None,
        yard_occupancy_pct: float = 0.0,
        timestamp: Optional[datetime] = None
    ) -> Dict[str, float]:
        """
        Extract 15 features for dwell time prediction.
        
        Returns dict of feature_name -> value
        """
        if timestamp is None:
            timestamp = datetime.utcnow()
        
        features = {}
        
        # 1. Container Size (one-hot encoded)
        features['size_20ft'] = 1.0 if size == '20FT' else 0.0
        features['size_40ft'] = 1.0 if size == '40FT' else 0.0
        features['size_45ft'] = 1.0 if size == '45FT' else 0.0
        
        # 2. Container Type (one-hot encoded)
        features['type_dry'] = 1.0 if container_type == 'DRY' else 0.0
        features['type_reefer'] = 1.0 if container_type == 'REEFER' else 0.0
        features['type_hazmat'] = 1.0 if container_type == 'HAZMAT' else 0.0
        features['type_oog'] = 1.0 if container_type == 'OOG' else 0.0
        
        # 3. Weight (normalized to 0-1 range, max 45000kg)
        features['weight_normalized'] = min(weight_kg / 45000.0, 1.0)
        
        # 4. Priority (1=urgent, 2=normal, 3=low)
        features['priority'] = float(priority)
        
        # 5. Destination Type (one-hot)
        features['dest_import'] = 1.0 if destination_type == 'IMPORT' else 0.0
        features['dest_export'] = 1.0 if destination_type == 'EXPORT' else 0.0
        features['dest_tranship'] = 1.0 if destination_type == 'TRANSHIP' else 0.0
        
        # 6. Temporal features
        features['day_of_week'] = float(timestamp.weekday())  # 0=Monday, 6=Sunday
        features['hour_of_day'] = float(timestamp.hour)
        features['is_weekend'] = 1.0 if timestamp.weekday() >= 5 else 0.0
        
        # 7. Historical averages (learned from past data)
        features['avg_dwell_by_type'] = self.avg_dwell_by_type.get(container_type, 48.0)
        features['avg_dwell_by_dest'] = self.avg_dwell_by_destination.get(destination_type, 48.0)
        
        # 8. Yard state
        features['yard_occupancy_pct'] = yard_occupancy_pct
        
        # 9. Has vessel (indicates vessel discharge/loading)
        features['has_vessel'] = 1.0 if vessel_name else 0.0
        
        return features
    
    def dwell_features_to_array(self, features: Dict[str, float]) -> List[float]:
        """Convert feature dict to ordered array for model input"""
        feature_order = [
            'size_20ft', 'size_40ft', 'size_45ft',
            'type_dry', 'type_reefer', 'type_hazmat', 'type_oog',
            'weight_normalized', 'priority',
            'dest_import', 'dest_export', 'dest_tranship',
            'day_of_week', 'hour_of_day', 'is_weekend',
            'avg_dwell_by_type', 'avg_dwell_by_dest',
            'yard_occupancy_pct', 'has_vessel'
        ]
        return [features.get(f, 0.0) for f in feature_order]
    
    # ============================================================
    # MOVE TIME FEATURES
    # ============================================================
    
    def extract_move_features(
        self,
        container_size: str,
        container_weight_kg: int,
        from_location: str,
        to_location: str,
        distance_m: float,
        equipment_type: str,
        equipment_location: Optional[str] = None,
        yard_congestion_pct: float = 0.0
    ) -> Dict[str, float]:
        """
        Extract 12 features for move time prediction.
        
        Returns dict of feature_name -> value
        """
        features = {}
        
        # 1. Container size
        features['size_20ft'] = 1.0 if container_size == '20FT' else 0.0
        features['size_40ft'] = 1.0 if container_size == '40FT' else 0.0
        features['size_45ft'] = 1.0 if container_size == '45FT' else 0.0
        
        # 2. Weight (normalized)
        features['weight_normalized'] = min(container_weight_kg / 45000.0, 1.0)
        
        # 3. Distance (normalized to 0-1, max 1000m)
        features['distance_normalized'] = min(distance_m / 1000.0, 1.0)
        
        # 4. Equipment type
        features['equip_rtg'] = 1.0 if equipment_type == 'RTG' else 0.0
        features['equip_reach_stacker'] = 1.0 if equipment_type == 'REACH_STACKER' else 0.0
        features['equip_empty_handler'] = 1.0 if equipment_type == 'EMPTY_HANDLER' else 0.0
        
        # 5. Equipment already at location?
        features['equip_at_from'] = 1.0 if equipment_location == from_location else 0.0
        
        # 6. Yard congestion
        features['yard_congestion_pct'] = yard_congestion_pct
        
        # 7. From/To same zone? (faster if yes)
        from_zone = from_location.split('_')[1][0] if '_' in from_location else 'X'
        to_zone = to_location.split('_')[1][0] if '_' in to_location else 'Y'
        features['same_zone'] = 1.0 if from_zone == to_zone else 0.0
        
        # 8. From gate? (different logistics)
        features['from_gate'] = 1.0 if from_location == 'GATE' else 0.0
        
        return features
    
    def move_features_to_array(self, features: Dict[str, float]) -> List[float]:
        """Convert feature dict to ordered array for model input"""
        feature_order = [
            'size_20ft', 'size_40ft', 'size_45ft',
            'weight_normalized', 'distance_normalized',
            'equip_rtg', 'equip_reach_stacker', 'equip_empty_handler',
            'equip_at_from', 'yard_congestion_pct',
            'same_zone', 'from_gate'
        ]
        return [features.get(f, 0.0) for f in feature_order]


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def calculate_distance(from_block: str, to_block: str, blocks_data: Dict) -> float:
    """
    Calculate distance between two blocks.
    Simple Manhattan distance for now.
    """
    # If blocks_data has coordinates, use them
    # For now, use a simple heuristic based on block IDs
    
    if from_block == to_block:
        return 0.0
    
    if from_block == 'GATE':
        # Use distance_from_gate_m if available
        to_block_data = blocks_data.get(to_block, {})
        return to_block_data.get('distance_from_gate_m', 300.0)
    
    if to_block == 'GATE':
        from_block_data = blocks_data.get(from_block, {})
        return from_block_data.get('distance_from_gate_m', 300.0)
    
    # Between two blocks - estimate based on zone difference
    from_zone = from_block.split('_')[1][0] if '_' in from_block else 'A'
    to_zone = to_block.split('_')[1][0] if '_' in to_block else 'A'
    
    if from_zone == to_zone:
        return 150.0  # Same zone
    else:
        return 400.0  # Different zones
