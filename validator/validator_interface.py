"""
SN DeltaRisk Validator Interface

Main validator class for the SN DeltaRisk subnet.
"""

import asyncio
import json
import logging
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict, field
import hashlib
import uuid

import bittensor as bt
import numpy as np

# Local imports
from scoring_engine import ScoringEngine, ScoringConfig
from outcome_tracker import OutcomeTracker, Outcome, OutcomeConfig

logger = logging.getLogger(__name__)

@dataclass
class ValidatorConfig:
    """Configuration for the DeltaRisk validator."""
    # Network configuration
    netuid: int = 100  # SN DeltaRisk subnet UID
    chain_endpoint: str = "ws://127.0.0.1:9944"
    
    # Validator identity
    wallet_name: str = "default"
    wallet_hotkey: str = "default"
    
    # Performance settings
    queries_per_epoch: int = 60
    miners_per_query: int = 20
    min_responses_per_query: int = 5
    max_response_time: int = 1800  # 30 minutes
    
    # Query generation
    target_networks: List[str] = field(default_factory=lambda: ["ethereum", "arbitrum"])
    risk_category_distribution: Dict[str, float] = field(default_factory=lambda: {
        "rug": 0.3,
        "malicious_approval": 0.25,
        "privileged_action": 0.2,
        "economic": 0.15,
        "governance": 0.1
    })
    
    # Scoring settings
    scoring_weights: Dict[str, float] = field(default_factory=lambda: {
        "accuracy": 0.4,
        "calibration": 0.3,
        "timeliness": 0.2,
        "novelty": 0.1
    })

@dataclass
class Query:
    """Risk assessment query."""
    query_id: str
    target_type: str
    target_address: str
    data_window: Dict[str, int]
    context: Dict[str, Any]
    metadata: Dict[str, Any]

@dataclass
class MinerPrediction:
    """Miner prediction with metadata."""
    query_id: str
    miner_id: str
    prediction: Dict[str, Any]
    metadata: Dict[str, Any]
    signature: str
    submission_time: datetime
    validation_status: str = "pending"
    processed: bool = False

class DeltaRiskValidator:
    """Main validator class for SN DeltaRisk subnet."""
    
    def __init__(self, config: ValidatorConfig = None):
        self.config = config or ValidatorConfig()
        
        # Initialize Bittensor components
        self.wallet = bt.wallet(name=self.config.wallet_name, hotkey=self.config.wallet_hotkey)
        self.subtensor = bt.subtensor(chain_endpoint=self.config.chain_endpoint)
        self.metagraph = self.subtensor.metagraph(self.config.netuid)
        
        # Initialize validator components
        scoring_config = ScoringConfig(
            accuracy_weight=self.config.scoring_weights.get("accuracy", 0.4),
            calibration_weight=self.config.scoring_weights.get("calibration", 0.3),
            timeliness_weight=self.config.scoring_weights.get("timeliness", 0.2),
            novelty_weight=self.config.scoring_weights.get("novelty", 0.1)
        )
        
        self.scoring_engine = ScoringEngine(scoring_config)
        self.outcome_tracker = OutcomeTracker(OutcomeConfig())
        
        # State
        self.is_running = False
        self.validator_id = self.wallet.hotkey.ss58_address
        self.current_queries: Dict[str, Query] = {}
        self.predictions: Dict[str, List[MinerPrediction]] = {}  # query_id -> predictions
        self.miner_stats: Dict[str, Dict[str, Any]] = {}
        
        # Performance tracking
        self.performance_metrics = {
            "queries_generated": 0,
            "predictions_received": 0,
            "outcomes_resolved": 0,
            "predictions_scored": 0,
            "rewards_distributed": 0
        }
        
        logger.info(f"Initialized DeltaRisk validator: {self.validator_id}")
    
    async def initialize(self):
        """Initialize validator components."""
        logger.info("Initializing validator...")
        
        await self.outcome_tracker.initialize()
        
        # Sync with metagraph
        self.metagraph.sync()
        
        logger.info("Validator initialization complete")
    
    async def run(self):
        """Main validator loop."""
        await self.initialize()
        
        self.is_running = True
        logger.info("Starting DeltaRisk validator main loop...")
        
        try:
            while self.is_running:
                # Generate queries if needed
                await self._generate_queries_if_needed()
                
                # Collect and validate predictions
                await self._collect_predictions()
                
                # Check for resolved outcomes
                await self._check_outcomes()
                
                # Score predictions with resolved outcomes
                await self._score_predictions()
                
                # Log performance periodically
                await self._log_performance()
                
                # Small sleep to prevent tight loop
                await asyncio.sleep(1)
                
        except KeyboardInterrupt:
            logger.info("Shutting down validator...")
        except Exception as e:
            logger.error(f"Error in validator loop: {e}")
        finally:
            self.is_running = False
            await self.shutdown()
    
    async def _generate_queries_if_needed(self):
        """Generate new queries if below target."""
        current_count = len(self.current_queries)
        target_count = self.config.queries_per_epoch
        
        if current_count < target_count * 0.8:
            needed = max(1, target_count - current_count)
            logger.info(f"Generating {needed} new queries")
            
            for _ in range(needed):
                query = await self._generate_query()
                self.current_queries[query.query_id] = query
                self.predictions[query.query_id] = []
            
            self.performance_metrics["queries_generated"] += needed
    
    async def _generate_query(self) -> Query:
        """Generate a risk assessment query."""
        # Select network
        network = np.random.choice(self.config.target_networks)
        
        # Select risk category based on distribution
        categories = list(self.config.risk_category_distribution.keys())
        probabilities = list(self.config.risk_category_distribution.values())
        category = np.random.choice(categories, p=probabilities)
        
        # Generate target address (simulated)
        target_address = "0x" + "".join([str(np.random.randint(0, 16)) for _ in range(40)])
        
        # Create query
        query = Query(
            query_id=str(uuid.uuid4()),
            target_type="contract",
            target_address=target_address,
            data_window={
                "start_block": 10000000,
                "end_block": 10001000
            },
            context={
                "network": network,
                "urgency": np.random.choice(["low", "medium", "high"]),
                "priority_categories": [category]
            },
            metadata={
                "query_timestamp": datetime.utcnow().isoformat() + "Z",
                "validator_id": self.validator_id,
                "expected_response_time": self.config.max_response_time
            }
        )
        
        logger.info(f"Generated query {query.query_id} for {target_address} ({category})")
        return query
    
    async def _collect_predictions(self):
        """Collect and validate predictions from miners."""
        # In production, this would listen for predictions from miners
        # For simulation, generate simulated predictions
        
        for query_id, query in list(self.current_queries.items()):
            if len(self.predictions[query_id]) < self.config.miners_per_query:
                # Simulate receiving a prediction
                if np.random.random() < 0.1:  # 10% chance per check
                    await self._simulate_prediction_reception(query)
    
    async def _simulate_prediction_reception(self, query: Query):
        """Simulate receiving a prediction (for testing)."""
        try:
            # Simulate miner prediction
            miner_id = f"miner_{np.random.randint(1000, 9999)}"
            
            # Generate risk score (simulated analysis)
            risk_score = np.random.beta(2, 5)
            
            # Adjust based on query context
            if query.context.get("urgency") == "high":
                risk_score = min(1.0, risk_score * 1.5)
            
            # Determine confidence
            confidence = 1.0 - abs(risk_score - 0.5) * 1.5
            
            # Create prediction
            prediction = {
                "risk_score": float(risk_score),
                "confidence": float(confidence),
                "risk_categories": ["rug"] if risk_score > 0.7 else ["economic"],
                "explanation": f"Simulated analysis of {query.target_address}",
                "prediction_window_days": 7,
                "key_evidence": ["Simulated evidence 1", "Simulated evidence 2"]
            }
            
            # Create miner prediction
            miner_prediction = MinerPrediction(
                query_id=query.query_id,
                miner_id=miner_id,
                prediction=prediction,
                metadata={
                    "submission_time": datetime.utcnow().isoformat() + "Z",
                    "analysis_duration_ms": np.random.randint(1000, 10000),
                    "data_sources": ["rpc", "explorer"]
                },
                signature=f"signature_{hashlib.sha256(query.query_id.encode()).hexdigest()[:64]}",
                submission_time=datetime.utcnow(),
                validation_status="valid"
            )
            
            # Store prediction
            self.predictions[query.query_id].append(miner_prediction)
            
            # Update miner stats
            if miner_id not in self.miner_stats:
                self.miner_stats[miner_id] = {
                    "total_predictions": 0,
                    "valid_predictions": 0,
                    "avg_score": 0.0,
                    "last_active": datetime.utcnow()
                }
            
            self.miner_stats[miner_id]["total_predictions"] += 1
            self.miner_stats[miner_id]["valid_predictions"] += 1
            self.miner_stats[miner_id]["last_active"] = datetime.utcnow()
            
            self.performance_metrics["predictions_received"] += 1
            
            logger.debug(f"Received prediction from {miner_id} for query {query.query_id}")
            
        except Exception as e:
            logger.error(f"Error simulating prediction: {e}")
    
    async def _check_outcomes(self):
        """Check for resolved outcomes of pending predictions."""
        for query_id, predictions in list(self.predictions.items()):
            if query_id not in self.current_queries:
                continue
            
            query = self.current_queries[query_id]
            
            # Check if any predictions are pending outcome
            pending_predictions = [p for p in predictions if not p.processed]
            if not pending_predictions:
                continue
            
            # Determine if outcome should be resolved
            # For simulation, resolve after simulated time
            query_time = datetime.fromisoformat(
                query.metadata["query_timestamp"].replace("Z", "+00:00")
            )
            
            # Use max prediction window
            max_window = max(
                p.prediction.get("prediction_window_days", 7) 
                for p in pending_predictions
            )
            expected_resolution = query_time + timedelta(days=max_window)
            
            if datetime.utcnow() >= expected_resolution:
                # Resolve outcome
                outcome = await self.outcome_tracker.resolve_outcome(
                    target_address=query.target_address,
                    network=query.context["network"],
                    prediction_window_days=max_window,
                    risk_categories=self._get_primary_risk_categories(predictions)
                )
                
                if outcome:
                    # Store outcome
                    await self.outcome_tracker.store_outcome(query_id, outcome)
                    
                    # Mark predictions as processed
                    for prediction in pending_predictions:
                        prediction.processed = True
                    
                    self.performance_metrics["outcomes_resolved"] += 1
                    
                    logger.info(f"Resolved outcome for query {query_id}: {outcome.risk_materialized}")
    
    def _get_primary_risk_categories(self, predictions: List[MinerPrediction]) -> List[str]:
        """Get most common risk categories from predictions."""
        if not predictions:
            return []
        
        all_categories = []
        for prediction in predictions:
            categories = prediction.prediction.get("risk_categories", [])
            all_categories.extend(categories)
        
        if not all_categories:
            return []
        
        # Count and return most common
        from collections import Counter
        counter = Counter(all_categories)
        return [category for category, _ in counter.most_common(3)]
    
    async def _score_predictions(self):
        """Score predictions with resolved outcomes."""
        scored_count = 0
        
        for query_id, predictions in self.predictions.items():
            # Get outcome
            outcome = await self.outcome_tracker.get_outcome(query_id)
            if not outcome:
                continue
            
            # Score each prediction
            for prediction in predictions:
                if prediction.processed and not hasattr(prediction, 'scores'):
                    # Get miner history
                    miner_history = self.miner_stats.get(prediction.miner_id, {})
                    
                    # Calculate scores
                    scores = self.scoring_engine.calculate_scores(
                        prediction=prediction.prediction,
                        outcome=asdict(outcome),
                        miner_history=miner_history
                    )
                    
                    # Store scores
                    prediction.scores = scores
                    scored_count += 1
        
        if scored_count > 0:
            self.performance_metrics["predictions_scored"] += scored_count
            logger.info(f"Scored {scored_count} predictions")
    
    async def _log_performance(self):
        """Log performance metrics periodically."""
        if int(time.time()) % 60 == 0:  # Every minute
            logger.info("Validator Performance:")
            for metric, value in self.performance_metrics.items():
                logger.info(f"  {metric}: {value}")
            
            # Log scoring engine metrics
            scoring_metrics = self.scoring_engine.get_performance_metrics()
            if scoring_metrics:
                logger.info(f"  Scoring accuracy: {scoring_metrics.get('accuracy_rate', 0):.1%}")
    
    async def shutdown(self):
        """Clean shutdown of validator."""
        logger.info("Shutting down validator...")
        
        await self.outcome_tracker.shutdown()
        
        # Cleanup old data
        await self._cleanup_old_data()
        
        logger.info("Validator shutdown complete")
    
    async def _cleanup_old_data(self):
        """Cleanup old queries and predictions."""
        cutoff_time = datetime.utcnow() - timedelta(days=7)
        
        # Cleanup old queries
        to_remove = []
        for query_id, query in self.current_queries.items():
            query_time = datetime.fromisoformat(
                query.metadata["query_timestamp"].replace("Z", "+00:00")
            )
            if query_time < cutoff_time:
                to_remove.append(query_id)
        
        for query_id in to_remove:
            del self.current_queries[query_id]
            del self.predictions[query_id]
        
        if to_remove:
            logger.info(f"Cleaned up {len(to_remove)} old queries")
        
        # Cleanup old outcomes
        await self.outcome_tracker.cleanup_old_outcomes(max_age_days=30)

def create_validator_from_args():
    """Create validator instance from command line arguments."""
    import argparse
    
    parser = argparse.ArgumentParser(description="SN DeltaRisk Validator")
    parser.add_argument("--wallet.name", default="default", help="Wallet name")
    parser.add_argument("--wallet.hotkey", default="default", help="Wallet hotkey")
    parser.add_argument("--netuid", type=int, default=100, help="Subnet UID")
    parser.add_argument("--chain-endpoint", default="ws://127.0.0.1:9944", 
                       help="Chain endpoint")
    parser.add_argument("--queries-per-epoch", type=int, default=60,
                       help="Queries to generate per epoch")
    
    args = parser.parse_args()
    
    config = ValidatorConfig(
        wallet_name=args.wallet_name,
        wallet_hotkey=args.wallet_hotkey,
        netuid=args.netuid,
        chain_endpoint=args.chain_endpoint,
        queries_per_epoch=args.queries_per_epoch
    )
    
    return DeltaRiskValidator(config)

async def main():
    """Main entry point for the validator."""
    validator = create_validator_from_args()
    await validator.run()

if __name__ == "__main__":
    asyncio.run(main())