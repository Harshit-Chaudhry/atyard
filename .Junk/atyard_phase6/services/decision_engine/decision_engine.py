"""
ATYard Decision Engine
Orchestrates Digital Twin, Rules Engine, ML Service, and Scoring
to make optimal storage location decisions
"""

import logging
import httpx
from typing import Dict, List, Any, Optional

from services.decision_engine.scorer import StorageScorer, ScoringWeights

logger = logging.getLogger(__name__)


class DecisionEngine:
    """
    Central decision engine that combines all services to make optimal decisions.
    
    Workflow:
    1. Query Digital Twin for available blocks
    2. Filter through Rules Engine for valid blocks
    3. Get ML predictions for each valid block
    4. Score each option
    5. Select best option
    """
    
    def __init__(
        self,
        twin_api_url: str = "http://localhost:8001",
        rules_api_url: str = "http://localhost:8003",
        ml_api_url: str = "http://localhost:8002",
        scorer_weights: Optional[ScoringWeights] = None
    ):
        self.twin_api_url = twin_api_url
        self.rules_api_url = rules_api_url
        self.ml_api_url = ml_api_url
        self.scorer = StorageScorer(weights=scorer_weights)
        
        logger.info("Decision Engine initialized")
        logger.info(f"  Digital Twin: {twin_api_url}")
        logger.info(f"  Rules Engine: {rules_api_url}")
        logger.info(f"  ML Service: {ml_api_url}")
    
    # ============================================================
    # MAIN DECISION FUNCTION
    # ============================================================
    
    async def select_storage_location(
        self,
        container_id: str,
        size: str,
        container_type: str,
        weight_kg: int,
        priority: int,
        destination_type: str,
        cargo_type: Optional[str] = None,
        temperature_required: Optional[int] = None,
        hazmat_class: Optional[str] = None,
        vessel_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Select optimal storage location for a container.
        
        Returns:
            {
                'selected_block_id': str,
                'score': float,
                'all_candidates': [...]  # All scored options
                'decision_summary': {...}
            }
        """
        logger.info(f"Making storage decision for {container_id}")
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                # Step 1: Get available blocks from Digital Twin
                available_blocks = await self._get_available_blocks(
                    client, container_type
                )
                
                if not available_blocks:
                    return {
                        'success': False,
                        'error': 'No available blocks in yard',
                        'container_id': container_id
                    }
                
                logger.info(f"  Found {len(available_blocks)} available blocks")
                
                # Step 2: Filter through Rules Engine
                valid_blocks = await self._filter_valid_blocks(
                    client,
                    container_data={
                        'container_id': container_id,
                        'type': container_type,
                        'size': size,
                        'weight_kg': weight_kg,
                        'temperature_required': temperature_required,
                        'hazmat_class': hazmat_class
                    },
                    blocks=available_blocks
                )
                
                if not valid_blocks:
                    return {
                        'success': False,
                        'error': 'No blocks pass safety/business rules',
                        'container_id': container_id,
                        'total_blocks_checked': len(available_blocks)
                    }
                
                logger.info(f"  {len(valid_blocks)} blocks pass rules validation")
                
                # Step 3: Get yard state for congestion
                yard_status = await self._get_yard_status(client)
                yard_congestion = yard_status.get('blocks', {}).get('overall_utilization_pct', 0)
                
                # Step 4: Score each valid block
                scored_blocks = []
                
                for block in valid_blocks:
                    # Get ML predictions
                    dwell_prediction = await self._predict_dwell_time(
                        client,
                        container_id=container_id,
                        size=size,
                        container_type=container_type,
                        weight_kg=weight_kg,
                        priority=priority,
                        destination_type=destination_type,
                        cargo_type=cargo_type,
                        vessel_name=vessel_name,
                        yard_occupancy_pct=yard_congestion
                    )
                    
                    move_prediction = await self._predict_move_time(
                        client,
                        container_size=size,
                        container_weight_kg=weight_kg,
                        from_location="GATE",
                        to_location=block['block_id'],
                        distance_m=block.get('distance_from_gate_m', 300),
                        equipment_type="RTG",
                        yard_congestion_pct=yard_congestion
                    )
                    
                    # Score this location
                    score_result = self.scorer.score_location(
                        container_data={
                            'container_id': container_id,
                            'type': container_type,
                            'destination_type': destination_type,
                            'weight_kg': weight_kg
                        },
                        block_data=block,
                        predicted_dwell_hrs=dwell_prediction.get('predicted_dwell_hrs', 48.0),
                        predicted_move_min=move_prediction.get('predicted_move_min', 8.0),
                        available_equipment_count=2,  # TODO: Query from Twin
                        yard_congestion_pct=yard_congestion
                    )
                    
                    scored_blocks.append(score_result)
                
                # Step 5: Select best option
                scored_blocks.sort(key=lambda x: x['total_score'], reverse=True)
                best_option = scored_blocks[0]
                
                logger.info(
                    f"  ✓ Decision made: {best_option['block_id']} "
                    f"(score: {best_option['total_score']}/100)"
                )
                
                return {
                    'success': True,
                    'container_id': container_id,
                    'selected_block_id': best_option['block_id'],
                    'score': best_option['total_score'],
                    'predicted_dwell_hrs': best_option['predicted_dwell_hrs'],
                    'predicted_move_min': best_option['predicted_move_min'],
                    'reasons': best_option['reasons'],
                    'all_candidates': scored_blocks,
                    'decision_summary': {
                        'total_blocks_available': len(available_blocks),
                        'blocks_passed_rules': len(valid_blocks),
                        'blocks_scored': len(scored_blocks),
                        'yard_congestion_pct': yard_congestion
                    }
                }
                
        except Exception as e:
            logger.error(f"Error in decision making: {e}")
            return {
                'success': False,
                'error': str(e),
                'container_id': container_id
            }
    
    # ============================================================
    # SERVICE INTEGRATION METHODS
    # ============================================================
    
    async def _get_available_blocks(
        self,
        client: httpx.AsyncClient,
        container_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get available blocks from Digital Twin"""
        try:
            url = f"{self.twin_api_url}/api/v1/blocks/available/list"
            if container_type:
                url += f"?container_type={container_type}"
            
            response = await client.get(url)
            response.raise_for_status()
            data = response.json()
            return data.get('blocks', [])
            
        except Exception as e:
            logger.error(f"Error querying Digital Twin: {e}")
            return []
    
    async def _filter_valid_blocks(
        self,
        client: httpx.AsyncClient,
        container_data: Dict[str, Any],
        blocks: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Filter blocks through Rules Engine"""
        try:
            # Convert to format Rules Engine expects
            blocks_for_rules = []
            for block in blocks:
                blocks_for_rules.append({
                    'block_id': block['block_id'],
                    'zone': block['zone'],
                    'total_slots': block.get('total_slots', 100),
                    'current_occupancy': block.get('occupied', 0),
                    'allows_reefer': block.get('allows_reefer', False),
                    'allows_hazmat': block.get('allows_hazmat', False),
                    'allows_oog': block.get('allows_oog', False),
                    'has_power_supply': block.get('has_power_supply', False),
                    'max_weight_per_slot': block.get('max_weight_per_slot', 45000)
                })
            
            response = await client.post(
                f"{self.rules_api_url}/api/v1/filter/valid-blocks",
                json={
                    'container': container_data,
                    'blocks': blocks_for_rules
                }
            )
            response.raise_for_status()
            data = response.json()
            return data.get('blocks', [])
            
        except Exception as e:
            logger.error(f"Error filtering through Rules Engine: {e}")
            return blocks  # Fallback: return all if rules check fails
    
    async def _predict_dwell_time(
        self,
        client: httpx.AsyncClient,
        **kwargs
    ) -> Dict[str, Any]:
        """Get dwell time prediction from ML Service"""
        try:
            response = await client.post(
                f"{self.ml_api_url}/api/v1/predict/dwell-time",
                json=kwargs
            )
            response.raise_for_status()
            return response.json()
            
        except Exception as e:
            logger.warning(f"Error getting dwell prediction: {e}")
            return {'predicted_dwell_hrs': 48.0, 'confidence': 0.0}  # Fallback
    
    async def _predict_move_time(
        self,
        client: httpx.AsyncClient,
        **kwargs
    ) -> Dict[str, Any]:
        """Get move time prediction from ML Service"""
        try:
            response = await client.post(
                f"{self.ml_api_url}/api/v1/predict/move-time",
                json=kwargs
            )
            response.raise_for_status()
            return response.json()
            
        except Exception as e:
            logger.warning(f"Error getting move prediction: {e}")
            return {'predicted_move_min': 8.0, 'confidence': 0.0}  # Fallback
    
    async def _get_yard_status(
        self,
        client: httpx.AsyncClient
    ) -> Dict[str, Any]:
        """Get overall yard status from Digital Twin"""
        try:
            response = await client.get(f"{self.twin_api_url}/api/v1/yard/status")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.warning(f"Error getting yard status: {e}")
            return {}
