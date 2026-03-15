"""
ATYard Decision Engine - Scoring System
Scores storage locations based on multiple factors
"""

import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ScoringWeights:
    """Weights for different scoring factors"""
    dwell_time_fit: float = 0.25       # How well dwell matches zone
    distance: float = 0.20              # Distance from gate/quay
    utilization: float = 0.15           # Block utilization balance
    move_time: float = 0.15             # Predicted move time
    zone_match: float = 0.10            # Type matches zone
    equipment_availability: float = 0.10 # Equipment nearby
    congestion: float = 0.05            # Yard congestion


class StorageScorer:
    """
    Scores storage locations for containers.
    
    Combines multiple factors:
    - Dwell time fit (short dwell → near gate, long dwell → storage)
    - Distance (minimize movement)
    - Block utilization (balance across yard)
    - Predicted move time
    - Zone matching
    - Equipment availability
    """
    
    def __init__(self, weights: Optional[ScoringWeights] = None):
        self.weights = weights or ScoringWeights()
        logger.info(f"Storage Scorer initialized with weights: {self.weights}")
    
    def score_location(
        self,
        container_data: Dict[str, Any],
        block_data: Dict[str, Any],
        predicted_dwell_hrs: float,
        predicted_move_min: float,
        available_equipment_count: int = 0,
        yard_congestion_pct: float = 0.0
    ) -> Dict[str, Any]:
        """
        Score a single storage location for a container.
        
        Returns:
            {
                'block_id': str,
                'total_score': float (0-100),
                'scores': {
                    'dwell_fit': float,
                    'distance': float,
                    ...
                },
                'reasons': [str]  # Human-readable reasons
            }
        """
        scores = {}
        reasons = []
        
        # 1. Dwell Time Fit Score
        dwell_score, dwell_reason = self._score_dwell_fit(
            predicted_dwell_hrs=predicted_dwell_hrs,
            block_zone=block_data['zone'],
            distance_from_gate=block_data.get('distance_from_gate_m', 500),
            distance_from_quay=block_data.get('distance_from_quay_m', 500),
            destination_type=container_data['destination_type']
        )
        scores['dwell_fit'] = dwell_score
        reasons.append(dwell_reason)
        
        # 2. Distance Score
        distance_score, distance_reason = self._score_distance(
            destination_type=container_data['destination_type'],
            distance_from_gate=block_data.get('distance_from_gate_m', 500),
            distance_from_quay=block_data.get('distance_from_quay_m', 500)
        )
        scores['distance'] = distance_score
        reasons.append(distance_reason)
        
        # 3. Utilization Score
        util_score, util_reason = self._score_utilization(
            current_occupancy=block_data['current_occupancy'],
            total_slots=block_data['total_slots']
        )
        scores['utilization'] = util_score
        reasons.append(util_reason)
        
        # 4. Move Time Score
        move_score = self._score_move_time(predicted_move_min)
        scores['move_time'] = move_score
        reasons.append(f"Move time: {predicted_move_min:.1f}min")
        
        # 5. Zone Match Score
        zone_score = self._score_zone_match(
            container_type=container_data['type'],
            block_zone=block_data['zone']
        )
        scores['zone_match'] = zone_score
        
        # 6. Equipment Availability Score
        equip_score = self._score_equipment_availability(available_equipment_count)
        scores['equipment'] = equip_score
        
        # 7. Congestion Score
        congestion_score = self._score_congestion(yard_congestion_pct)
        scores['congestion'] = congestion_score
        
        # Calculate weighted total
        total_score = (
            scores['dwell_fit'] * self.weights.dwell_time_fit +
            scores['distance'] * self.weights.distance +
            scores['utilization'] * self.weights.utilization +
            scores['move_time'] * self.weights.move_time +
            scores['zone_match'] * self.weights.zone_match +
            scores['equipment'] * self.weights.equipment_availability +
            scores['congestion'] * self.weights.congestion
        )
        
        return {
            'block_id': block_data['block_id'],
            'total_score': round(total_score, 2),
            'scores': {k: round(v, 2) for k, v in scores.items()},
            'reasons': reasons,
            'predicted_dwell_hrs': predicted_dwell_hrs,
            'predicted_move_min': predicted_move_min
        }
    
    # ============================================================
    # INDIVIDUAL SCORING FUNCTIONS
    # ============================================================
    
    def _score_dwell_fit(
        self,
        predicted_dwell_hrs: float,
        block_zone: str,
        distance_from_gate: float,
        distance_from_quay: float,
        destination_type: str
    ) -> tuple[float, str]:
        """
        Score how well the dwell time fits the location.
        
        Logic:
        - Short dwell (< 24h) → prefer near gate/quay
        - Medium dwell (24-72h) → normal zones
        - Long dwell (> 72h) → storage/long-term zones
        """
        score = 50.0  # Base score
        
        if predicted_dwell_hrs < 24:
            # Short dwell - prefer near gate/quay
            if block_zone in ['EXPORT', 'TRANSHIP']:
                score = 90.0
                reason = "Short dwell matches quick-turnover zone"
            elif distance_from_gate < 200 or distance_from_quay < 200:
                score = 85.0
                reason = "Short dwell, close to gate/quay"
            else:
                score = 60.0
                reason = "Short dwell but far from exits"
        
        elif predicted_dwell_hrs < 72:
            # Medium dwell - standard zones
            if block_zone in ['IMPORT', 'EXPORT']:
                score = 85.0
                reason = "Medium dwell fits standard zone"
            else:
                score = 70.0
                reason = "Medium dwell, acceptable location"
        
        else:
            # Long dwell - storage zones
            if block_zone == 'STORAGE':
                score = 95.0
                reason = "Long dwell perfect for storage zone"
            elif block_zone == 'EMPTY':
                score = 80.0
                reason = "Long dwell, empty zone acceptable"
            else:
                score = 65.0
                reason = "Long dwell but occupying active zone"
        
        return score, reason
    
    def _score_distance(
        self,
        destination_type: str,
        distance_from_gate: float,
        distance_from_quay: float
    ) -> tuple[float, str]:
        """Score based on distance to relevant exit point"""
        
        # Determine which distance matters
        if destination_type == 'EXPORT':
            relevant_distance = distance_from_quay
            exit_point = "quay"
        elif destination_type in ['IMPORT', 'TRANSHIP']:
            relevant_distance = distance_from_gate
            exit_point = "gate"
        else:
            relevant_distance = min(distance_from_gate, distance_from_quay)
            exit_point = "exit"
        
        # Score: closer = better (0-1000m scale)
        if relevant_distance < 200:
            score = 100.0
            reason = f"Very close to {exit_point} ({relevant_distance:.0f}m)"
        elif relevant_distance < 400:
            score = 85.0
            reason = f"Close to {exit_point} ({relevant_distance:.0f}m)"
        elif relevant_distance < 600:
            score = 70.0
            reason = f"Moderate distance to {exit_point} ({relevant_distance:.0f}m)"
        else:
            score = 55.0
            reason = f"Far from {exit_point} ({relevant_distance:.0f}m)"
        
        return score, reason
    
    def _score_utilization(
        self,
        current_occupancy: int,
        total_slots: int
    ) -> tuple[float, str]:
        """
        Score based on block utilization.
        
        Goal: Balance utilization across yard (prefer 40-80% range)
        """
        utilization_pct = (current_occupancy / total_slots) * 100
        
        if utilization_pct < 20:
            score = 75.0
            reason = f"Block underutilized ({utilization_pct:.0f}%)"
        elif 40 <= utilization_pct <= 80:
            score = 95.0
            reason = f"Optimal utilization ({utilization_pct:.0f}%)"
        elif utilization_pct < 90:
            score = 80.0
            reason = f"Good utilization ({utilization_pct:.0f}%)"
        else:
            score = 60.0
            reason = f"Nearly full ({utilization_pct:.0f}%)"
        
        return score, reason
    
    def _score_move_time(self, predicted_move_min: float) -> float:
        """Score based on predicted move time (faster = better)"""
        # Normalize: 5min = 100, 15min = 50, 25min+ = 20
        if predicted_move_min <= 5:
            return 100.0
        elif predicted_move_min <= 10:
            return 90.0 - (predicted_move_min - 5) * 4
        elif predicted_move_min <= 15:
            return 70.0 - (predicted_move_min - 10) * 2
        else:
            return max(40.0, 70 - (predicted_move_min - 15) * 3)
    
    def _score_zone_match(self, container_type: str, block_zone: str) -> float:
        """Score based on container type matching block zone"""
        
        # Perfect matches
        perfect_matches = {
            'REEFER': ['REEFER'],
            'HAZMAT': ['HAZMAT'],
            'EMPTY': ['EMPTY'],
            'OOG': ['IMPORT', 'EXPORT', 'STORAGE']
        }
        
        if container_type in perfect_matches:
            if block_zone in perfect_matches[container_type]:
                return 100.0
            else:
                return 60.0
        
        # DRY containers are flexible
        if container_type == 'DRY':
            if block_zone in ['IMPORT', 'EXPORT', 'STORAGE', 'TRANSHIP']:
                return 95.0
            else:
                return 70.0
        
        return 80.0  # Default
    
    def _score_equipment_availability(self, available_count: int) -> float:
        """Score based on available equipment nearby"""
        if available_count >= 3:
            return 100.0
        elif available_count >= 2:
            return 85.0
        elif available_count >= 1:
            return 70.0
        else:
            return 50.0
    
    def _score_congestion(self, yard_congestion_pct: float) -> float:
        """Score based on overall yard congestion (lower = better)"""
        if yard_congestion_pct < 50:
            return 100.0
        elif yard_congestion_pct < 70:
            return 85.0
        elif yard_congestion_pct < 85:
            return 70.0
        else:
            return 55.0
