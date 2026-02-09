"""
SN DeltaRisk Scoring Engine

Multi-dimensional scoring system for evaluating miner predictions.
"""

import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

@dataclass
class ScoringConfig:
    """Configuration for the scoring engine."""
    # Dimension weights (must sum to 1.0)
    accuracy_weight: float = 0.4
    calibration_weight: float = 0.3
    timeliness_weight: float = 0.2
    novelty_weight: float = 0.1
    
    # Calibration scoring
    calibration_buckets: int = 10
    min_predictions_for_calibration: int = 10
    calibration_smoothing: float = 0.1
    
    # Timeliness scoring
    timeliness_decay_factor: float = 2.0
    max_response_time: int = 1800  # 30 minutes
    early_bonus_threshold: float = 0.25
    
    # Novelty scoring
    novelty_multiplier: float = 2.0
    consensus_threshold: float = 0.7
    min_predictions_for_consensus: int = 5
    
    # General
    risk_threshold: float = 0.5

@dataclass 
class DimensionScores:
    """Individual dimension scores."""
    accuracy: float = 0.0
    calibration: float = 0.0
    timeliness: float = 0.0
    novelty: float = 0.0
    
    def to_dict(self) -> Dict[str, float]:
        return {
            "accuracy": self.accuracy,
            "calibration": self.calibration,
            "timeliness": self.timeliness,
            "novelty": self.novelty
        }

class ScoringEngine:
    """Main scoring engine for SN DeltaRisk."""
    
    def __init__(self, config: ScoringConfig = None):
        self.config = config or ScoringConfig()
        self.scoring_history: List[Dict] = []
        
        # Validate weights
        total = sum([self.config.accuracy_weight, self.config.calibration_weight,
                    self.config.timeliness_weight, self.config.novelty_weight])
        if abs(total - 1.0) > 0.001:
            raise ValueError(f"Scoring weights must sum to 1.0, got {total}")
    
    def calculate_scores(self, prediction: Dict[str, Any], outcome: Dict[str, Any],
                        miner_history: Optional[Dict[str, Any]] = None,
                        consensus: Optional[Dict[str, Any]] = None,
                        all_predictions: Optional[List[Dict]] = None) -> Dict[str, Any]:
        """
        Calculate all scores for a prediction.
        
        Args:
            prediction: Miner prediction
            outcome: Ground truth outcome
            miner_history: Miner historical performance
            consensus: Consensus data for the query
            all_predictions: All predictions for the query
            
        Returns:
            Dictionary containing all scores
        """
        try:
            dimension_scores = DimensionScores()
            
            # 1. Accuracy score
            dimension_scores.accuracy = self._calculate_accuracy_score(prediction, outcome)
            
            # 2. Calibration score
            dimension_scores.calibration = self._calculate_calibration_score(
                prediction, outcome, miner_history
            )
            
            # 3. Timeliness score
            dimension_scores.timeliness = self._calculate_timeliness_score(
                prediction, outcome, all_predictions
            )
            
            # 4. Novelty score
            dimension_scores.novelty = self._calculate_novelty_score(
                prediction, outcome, consensus, all_predictions
            )
            
            # Calculate composite score
            composite_score = self._calculate_composite_score(dimension_scores)
            
            # Prepare result
            result = {
                "dimension_scores": dimension_scores.to_dict(),
                "composite_score": composite_score,
                "weights": {
                    "accuracy": self.config.accuracy_weight,
                    "calibration": self.config.calibration_weight,
                    "timeliness": self.config.timeliness_weight,
                    "novelty": self.config.novelty_weight
                },
                "prediction_summary": {
                    "risk_score": prediction.get("risk_score", 0.5),
                    "confidence": prediction.get("confidence", 0.5),
                    "predicted_risk": prediction.get("risk_score", 0.5) > self.config.risk_threshold,
                    "actual_risk": outcome.get("risk_materialized", False),
                    "was_correct": dimension_scores.accuracy == 1.0
                }
            }
            
            # Store in history
            self.scoring_history.append({
                "timestamp": datetime.utcnow().isoformat(),
                "miner_id": prediction.get("miner_id", "unknown"),
                "query_id": prediction.get("query_id", "unknown"),
                **result
            })
            
            # Keep history manageable
            if len(self.scoring_history) > 10000:
                self.scoring_history = self.scoring_history[-10000:]
            
            return result
            
        except Exception as e:
            logger.error(f"Error calculating scores: {e}")
            return {
                "dimension_scores": {"accuracy": 0.0, "calibration": 0.0, 
                                   "timeliness": 0.0, "novelty": 0.0},
                "composite_score": 0.0,
                "weights": self.config.__dict__,
                "error": str(e)
            }
    
    def _calculate_accuracy_score(self, prediction: Dict, outcome: Dict) -> float:
        """Calculate accuracy score (1.0 if correct, 0.0 if incorrect)."""
        predicted_risk = prediction.get("risk_score", 0.5) > self.config.risk_threshold
        actual_risk = outcome.get("risk_materialized", False)
        
        return 1.0 if predicted_risk == actual_risk else 0.0
    
    def _calculate_calibration_score(self, prediction: Dict, outcome: Dict,
                                   miner_history: Optional[Dict]) -> float:
        """Calculate calibration score (confidence matching accuracy)."""
        confidence = prediction.get("confidence", 0.5)
        was_correct = (prediction.get("risk_score", 0.5) > self.config.risk_threshold) == outcome.get("risk_materialized", False)
        accuracy = 1.0 if was_correct else 0.0
        
        # Individual calibration error
        individual_error = abs(confidence - accuracy)
        
        # Historical calibration if available
        historical_error = 0.0
        if miner_history and miner_history.get("total_predictions", 0) >= self.config.min_predictions_for_calibration:
            historical_error = self._calculate_historical_calibration_error(
                confidence, miner_history
            )
        
        # Combine errors
        if miner_history and miner_history.get("total_predictions", 0) >= self.config.min_predictions_for_calibration:
            historical_weight = min(0.7, miner_history["total_predictions"] / 100)
            individual_weight = 1.0 - historical_weight
            
            combined_error = (individual_error * individual_weight + 
                            historical_error * historical_weight)
        else:
            combined_error = individual_error
        
        # Convert error to score
        calibration_score = max(0.0, 1.0 - combined_error)
        
        return calibration_score
    
    def _calculate_historical_calibration_error(self, confidence: float,
                                              miner_history: Dict) -> float:
        """Calculate expected calibration error based on historical performance."""
        # Simplified implementation
        # In production, would use calibration buckets
        
        if miner_history.get("predictions"):
            # Calculate historical accuracy
            historical_accuracy = miner_history.get("accuracy", 0.5)
            expected_error = abs(confidence - historical_accuracy)
        else:
            expected_error = 0.5
        
        return expected_error
    
    def _calculate_timeliness_score(self, prediction: Dict, outcome: Dict,
                                  all_predictions: Optional[List[Dict]]) -> float:
        """Calculate timeliness score (earlier correct predictions get higher scores)."""
        # Only reward timeliness for correct predictions
        predicted_risk = prediction.get("risk_score", 0.5) > self.config.risk_threshold
        actual_risk = outcome.get("risk_materialized", False)
        
        if predicted_risk != actual_risk:
            return 0.0
        
        # Get submission time
        submission_time_str = prediction.get("metadata", {}).get("submission_time")
        if not submission_time_str:
            return 0.5  # Default if no time
        
        try:
            submission_time = datetime.fromisoformat(submission_time_str.replace("Z", "+00:00"))
            
            # Calculate time advantage relative to other predictions
            if all_predictions:
                # Find earliest submission
                submission_times = []
                for p in all_predictions:
                    p_time_str = p.get("metadata", {}).get("submission_time")
                    if p_time_str:
                        p_time = datetime.fromisoformat(p_time_str.replace("Z", "+00:00"))
                        submission_times.append(p_time)
                
                if submission_times:
                    earliest_submission = min(submission_times)
                    query_time = earliest_submission - timedelta(minutes=5)  # Assume query 5 min earlier
                else:
                    query_time = submission_time - timedelta(minutes=30)
            else:
                query_time = submission_time - timedelta(minutes=30)
            
            # Calculate normalized time advantage
            total_window_seconds = self.config.max_response_time
            elapsed_seconds = (submission_time - query_time).total_seconds()
            
            if elapsed_seconds <= 0:
                time_advantage = 1.0
            elif elapsed_seconds >= total_window_seconds:
                time_advantage = 0.0
            else:
                time_advantage = 1.0 - (elapsed_seconds / total_window_seconds)
            
            # Apply exponential decay
            decayed_score = time_advantage ** (1.0 / self.config.timeliness_decay_factor)
            
            # Early bonus
            if time_advantage > (1.0 - self.config.early_bonus_threshold):
                bonus = 1.0 + (time_advantage - (1.0 - self.config.early_bonus_threshold)) / self.config.early_bonus_threshold
                decayed_score *= min(bonus, 1.2)
            
            return decayed_score
            
        except Exception as e:
            logger.error(f"Error calculating timeliness: {e}")
            return 0.5
    
    def _calculate_novelty_score(self, prediction: Dict, outcome: Dict,
                               consensus: Optional[Dict],
                               all_predictions: Optional[List[Dict]]) -> float:
        """Calculate novelty score (rewards correct divergent predictions)."""
        # Only reward novelty for correct predictions
        predicted_risk = prediction.get("risk_score", 0.5) > self.config.risk_threshold
        actual_risk = outcome.get("risk_materialized", False)
        
        if predicted_risk != actual_risk:
            return 0.0
        
        # Calculate consensus if not provided
        if consensus is None and all_predictions is not None:
            consensus = self._calculate_consensus(all_predictions)
        
        if consensus is None:
            return 0.0
        
        # Check if enough predictions for meaningful consensus
        if consensus.get("prediction_count", 0) < self.config.min_predictions_for_consensus:
            return 0.0
        
        # Calculate divergence from consensus
        risk_divergence = abs(
            prediction.get("risk_score", 0.5) - consensus.get("median_risk_score", 0.5)
        )
        confidence_divergence = abs(
            prediction.get("confidence", 0.5) - consensus.get("median_confidence", 0.5)
        )
        
        # Combined divergence
        divergence = (risk_divergence + confidence_divergence) / 2
        
        # Calculate novelty score
        novelty_score = min(1.0, divergence * self.config.novelty_multiplier)
        
        # Penalize arbitrary divergence without evidence
        if divergence > 0.3 and len(prediction.get("key_evidence", [])) < 2:
            novelty_score *= 0.5
        
        return novelty_score
    
    def _calculate_consensus(self, predictions: List[Dict]) -> Dict[str, Any]:
        """Calculate consensus data from predictions."""
        if not predictions:
            return {}
        
        risk_scores = [p.get("risk_score", 0.5) for p in predictions]
        confidences = [p.get("confidence", 0.5) for p in predictions]
        
        return {
            "median_risk_score": float(np.median(risk_scores)),
            "median_confidence": float(np.median(confidences)),
            "risk_score_std": float(np.std(risk_scores)) if len(risk_scores) > 1 else 0.0,
            "confidence_std": float(np.std(confidences)) if len(confidences) > 1 else 0.0,
            "prediction_count": len(predictions)
        }
    
    def _calculate_composite_score(self, dimension_scores: DimensionScores) -> float:
        """Calculate composite score from dimension scores."""
        composite = (
            dimension_scores.accuracy * self.config.accuracy_weight +
            dimension_scores.calibration * self.config.calibration_weight +
            dimension_scores.timeliness * self.config.timeliness_weight +
            dimension_scores.novelty * self.config.novelty_weight
        )
        
        return max(0.0, min(1.0, composite))
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get performance metrics from scoring history."""
        if not self.scoring_history:
            return {}
        
        # Extract recent scores
        recent_scores = self.scoring_history[-1000:]
        
        composite_scores = [s["composite_score"] for s in recent_scores]
        accuracy_scores = [s["dimension_scores"]["accuracy"] for s in recent_scores]
        calibration_scores = [s["dimension_scores"]["calibration"] for s in recent_scores]
        timeliness_scores = [s["dimension_scores"]["timeliness"] for s in recent_scores]
        novelty_scores = [s["dimension_scores"]["novelty"] for s in recent_scores]
        
        # Calculate correctness rate
        correct_predictions = sum(1 for s in recent_scores if s["prediction_summary"]["was_correct"])
        accuracy_rate = correct_predictions / len(recent_scores) if recent_scores else 0
        
        return {
            "total_scored": len(self.scoring_history),
            "recent_scored": len(recent_scores),
            "accuracy_rate": accuracy_rate,
            "average_scores": {
                "composite": float(np.mean(composite_scores)) if composite_scores else 0,
                "accuracy": float(np.mean(accuracy_scores)) if accuracy_scores else 0,
                "calibration": float(np.mean(calibration_scores)) if calibration_scores else 0,
                "timeliness": float(np.mean(timeliness_scores)) if timeliness_scores else 0,
                "novelty": float(np.mean(novelty_scores)) if novelty_scores else 0
            }
        }

# Example usage
if __name__ == "__main__":
    # Create scoring engine
    config = ScoringConfig()
    engine = ScoringEngine(config)
    
    # Example prediction
    prediction = {
        "miner_id": "miner_123",
        "query_id": "query_456",
        "risk_score": 0.85,
        "confidence": 0.90,
        "key_evidence": ["Owner controls liquidity", "Recent large mint"],
        "metadata": {
            "submission_time": "2024-01-15T10:30:00Z"
        }
    }
    
    # Example outcome
    outcome = {
        "risk_materialized": True,
        "outcome_confidence": 0.95
    }
    
    # Example miner history
    miner_history = {
        "total_predictions": 50,
        "accuracy": 0.75,
        "predictions": [(0.8, True), (0.9, True), (0.6, False)]
    }
    
    # Calculate scores
    scores = engine.calculate_scores(prediction, outcome, miner_history)
    
    print("Scoring Results:")
    print(f"Composite Score: {scores['composite_score']:.3f}")
    print("Dimension Scores:")
    for dimension, score in scores["dimension_scores"].items():
        print(f"  {dimension}: {score:.3f}")
    print(f"Prediction correct: {scores['prediction_summary']['was_correct']}")