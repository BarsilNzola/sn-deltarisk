# Scoring Formula Specification

## Overview

The scoring formula quantifies the quality of miner predictions across multiple dimensions: accuracy, calibration, timeliness, and novelty. Each dimension contributes to a composite score that determines reward allocation.

## Core Scoring Dimensions

### 1. Accuracy Score (A)

#### Definition
Measures whether the predicted risk materialized within the specified time window.

#### Calculation
A_i = {
        1.0 if prediction correct (risk materialized and predicted, or not materialized and not predicted)
        0.0 if prediction incorrect
        0.5 if outcome inconclusive (no scoring impact)
    }


#### Threshold Determination
Risk materialization requires:

    Financial loss > $10,000 USD equivalent
    OR

    Malicious action confirmed with high confidence
    OR

    Contract behavior matching high-risk patterns

Thresholds adjustable based on:

    Network consensus

    Historical performance

    Risk category specifics


### 2. Calibration Score (C)

#### Definition
Measures how well the stated confidence matches empirical accuracy over multiple predictions.

#### Individual Prediction Calibration
For prediction j by miner i:
error_ij = |confidence_ij - accuracy_ij|
Where accuracy_ij ∈ {0, 1} (binary outcome)


#### Aggregate Calibration
C_i = 1 - (1/n) * Σ(error_ij) for j = 1 to n predictions
Range: [0, 1], where 1 indicates perfect calibration


#### Confidence Bucket Calibration
Predictions grouped by confidence ranges:
Low: [0.0, 0.3]
Medium: (0.3, 0.7]
High: (0.7, 1.0]

Bucket calibration: actual accuracy within each bucket
Penalty for systematic over/under confidence


### 3. Timeliness Score (T)

#### Definition
Rewards earlier correct predictions relative to the consensus or outcome revelation time.

#### Time Decay Function
For correct prediction j submitted at time t_submit:
t_earliest = earliest submission among all miners for this query
t_deadline = query submission deadline

delay_ratio = (t_submit - t_earliest) / (t_deadline - t_earliest)
T_j = exp(-λ * delay_ratio)

Where:
λ = decay parameter (default: 2.0)
T_j ∈ (0, 1]


#### Early Prediction Bonus
Extra bonus for predictions submitted significantly early:
T_bonus = 1.2 if t_submit < t_earliest + 0.25*(t_deadline - t_earliest)
Applied multiplicatively to T_j


#### Incorrect Prediction Penalty
Incorrect predictions receive T_j = 0
No timeliness credit for wrong predictions, regardless of earliness


### 4. Novelty Score (N)

#### Definition
Rewards correct predictions that diverge from the miner consensus.

#### Consensus Calculation
For query q:
consensus_score_q = median(risk_score_i) for all miners i
consensus_confidence_q = median(confidence_i) for all miners i


#### Divergence Measurement
For miner i's prediction on query q:
score_divergence = |risk_score_i - consensus_score_q|
confidence_divergence = |confidence_i - consensus_confidence_q|

raw_divergence = (score_divergence + confidence_divergence) / 2


#### Novelty Reward Function
Only applies to CORRECT predictions:
If prediction correct:
N_i = min(raw_divergence * novelty_multiplier, 1.0)
Else:
N_i = 0

novelty_multiplier = 2.0 (amplifies divergence impact)


#### Anti-Arbitrary Divergence
Penalty for consistent divergence without accuracy:
If N_avg > 0.7 and A_avg < 0.6: novelty_weight reduced
Prevents gaming through arbitrary disagreement


## Composite Score Calculation

### Weighted Sum Formula
S_i = w1 * A_i + w2 * C_i + w3 * T_i + w4 * N_i

Default weights:
w1 = 0.40 (Accuracy)
w2 = 0.30 (Calibration)
w3 = 0.20 (Timeliness)
w4 = 0.10 (Novelty)

Constraint: Σw = 1.0


### Normalization
To ensure fair competition across varying query volumes:
S_normalized_i = (S_i - μ_S) / σ_S * 0.1 + 0.5

Where:
μ_S = mean score of all miners
σ_S = standard deviation of scores

This produces scores roughly centered around 0.5


### Historical Performance Integration
Final score includes historical performance:
S_final_i = α * S_current_i + (1-α) * S_historical_i

Where:
α = 0.7 (current performance weight)
S_historical_i = exponentially weighted moving average of past scores
Decay factor: 0.95 per epoch


## Reward Allocation

### Score to Reward Mapping
Total miner reward pool: R_total
Number of miners: N

Base allocation:
R_base_i = R_total * (S_final_i / ΣS_final_j)


### Stake-Based Multiplier
To prevent Sybil attacks and encourage commitment:
M_stake_i = 1 + ln(1 + stake_i / median_stake)
Capped at M_max = 2.0

Final reward:
R_final_i = R_base_i * min(M_stake_i, M_max)


### Minimum Performance Threshold
Miners must maintain minimum performance:
If S_final_i < S_min for 3 consecutive epochs:
Rewards reduced by 50%
If S_final_i < S_min for 5 consecutive epochs:
Temporary suspension

S_min = 0.3 (adjustable based on network performance)


## Special Cases and Edge Conditions

### Low Participation Queries
If fewer than 5 miners respond to a query:
Scores for that query are weighted at 50%
Prevents gaming through selective participation


### Ambiguous Outcomes
If outcome determination confidence < 0.8:
Query excluded from scoring
Miners notified of exclusion


### Prediction Window Violations
If prediction made after outcome becomes knowable:
Score set to 0 for that prediction
Penalty applied to historical performance


## Dynamic Parameter Adjustment

### Adaptive Weights
Weights adjust based on network performance metrics:
If average accuracy < 0.6: w1 increases by 5%
If average calibration error > 0.3: w2 increases by 5%
If average response time > 50% of window: w3 decreases by 5%
If consensus too high (>0.9): w4 increases by 5%

Maximum adjustment: 5% per epoch
Minimum weight: 0.1 for any dimension


### Difficulty Scaling
Score scaling based on query difficulty:
Difficulty factor D ∈ [0.8, 1.2]
S_scaled_i = S_i * D

Difficulty determined by:

    Target complexity

    Data availability

    Historical prediction accuracy for similar targets


## Validation and Verification

### Score Auditing
Regular audits of scoring calculations:

    Independent validator verification

    Statistical consistency checks

    Historical score review

    Cross-epoch comparison


### Dispute Resolution
Formal process for score disputes:

    Miner submits dispute with evidence

    Validator committee review (3 validators)

    If disagreement persists: community vote

    Final decision implemented with next epoch


### Transparency Requirements
All scoring parameters publicly available:

    Current weights and parameters

    Historical adjustments

    Miner score distributions

    Query difficulty assessments


## Implementation Considerations

### Computational Efficiency
Batch processing of scores
Cached intermediate calculations
Parallel processing where possible
Incremental updates for new predictions


### Storage Requirements
Store raw scores for audit purposes
Keep historical parameters for consistency
Maintain prediction-outcome pairs for calibration
Archive scoring decisions for transparency


### Privacy Protection
Aggregate scores publicly available
Individual prediction scores available to miner
Anonymized data for research purposes
No personally identifiable information stored


This scoring formula creates a robust, multi-dimensional evaluation system that rewards genuine predictive intelligence while discouraging gaming and maintaining network security.
