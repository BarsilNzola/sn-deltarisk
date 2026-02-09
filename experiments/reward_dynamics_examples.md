Reward Dynamics Examples and Analysis
=====================================

Overview
--------

This document provides concrete examples of how the SN DeltaRisk reward system operates under different scenarios. These examples illustrate the multi-dimensional scoring system, incentive alignment, and anti-gaming mechanisms.

Example 1: Basic Prediction Scoring
-----------------------------------

### Scenario

Three miners (Alice, Bob, Charlie) predict on the same contract address. The contract experiences a rug pull 5 days later.

#### Miner Predictions:

Alice:
- Risk Score: 0.85 (predicts risk)
- Confidence: 0.90
- Submission Time: 1 hour after query
- Explanation: Comprehensive analysis of owner privileges

Bob:
- Risk Score: 0.45 (predicts no risk)
- Confidence: 0.70
- Submission Time: 2 hours after query
- Explanation: Limited analysis, focuses on tokenomics only

Charlie:
- Risk Score: 0.80 (predicts risk)
- Confidence: 0.60
- Submission Time: 30 minutes after query (earliest)
- Explanation: Identifies liquidity lock issue

### Outcome

Risk materialized: YES (rug pull occurred)

### Score Calculation

#### Accuracy Score (A)

-   Alice: 1.0 (correct - predicted risk)

-   Bob: 0.0 (incorrect - predicted no risk)

-   Charlie: 1.0 (correct - predicted risk)

#### Calibration Score (C)

Formula: C = 1 - |confidence - accuracy|

-   Alice: 1 - |0.90 - 1.0| = 0.90

-   Bob: 1 - |0.70 - 0.0| = 0.30

-   Charlie: 1 - |0.60 - 1.0| = 0.60

#### Timeliness Score (T)

Formula: T = exp(-λ * delay_ratio), λ=2.0\
Earliest submission: Charlie at 30min\
Deadline: 24 hours

Delay ratios:

-   Alice: (60 - 30) / (1440 - 30) = 0.021

-   Bob: (120 - 30) / (1440 - 30) = 0.064

-   Charlie: (30 - 30) / (1440 - 30) = 0.0

Scores:

-   Alice: exp(-2 * 0.021) = 0.959

-   Bob: exp(-2 * 0.064) = 0.880

-   Charlie: exp(-2 * 0.0) = 1.000

Early bonus (first 25% of window):\
Charlie submitted in first 6 hours (25% of 24h): Bonus 1.2\
Charlie final T: 1.000 * 1.2 = 1.200 (capped at 1.0)

#### Novelty Score (N)

Consensus calculation:

-   Median risk score: (0.85, 0.45, 0.80) → 0.80

-   Median confidence: (0.90, 0.70, 0.60) → 0.70

Divergence (only for correct predictions):\
Alice divergence: (|0.85-0.80| + |0.90-0.70|)/2 = (0.05 + 0.20)/2 = 0.125\
Charlie divergence: (|0.80-0.80| + |0.60-0.70|)/2 = (0.0 + 0.10)/2 = 0.05

Novelty scores (multiplier=2.0):

-   Alice: min(0.125 * 2.0, 1.0) = 0.250

-   Charlie: min(0.05 * 2.0, 1.0) = 0.100

-   Bob: 0.0 (incorrect prediction)

### Composite Scores

Weights: Accuracy(0.4), Calibration(0.3), Timeliness(0.2), Novelty(0.1)

Alice: (1.0*0.4) + (0.90*0.3) + (0.959*0.2) + (0.250*0.1) = 0.400 + 0.270 + 0.192 + 0.025 = 0.887

Bob: (0.0*0.4) + (0.30*0.3) + (0.880*0.2) + (0.0*0.1) = 0.0 + 0.090 + 0.176 + 0.0 = 0.266

Charlie: (1.0*0.4) + (0.60*0.3) + (1.000*0.2) + (0.100*0.1) = 0.400 + 0.180 + 0.200 + 0.010 = 0.790

### Reward Distribution

Total rewards for this query: 10 TAO\
Miner scores: Alice=0.887, Bob=0.266, Charlie=0.790\
Total score: 0.887 + 0.266 + 0.790 = 1.943

Rewards:

-   Alice: (0.887 / 1.943) * 10 = 4.56 TAO

-   Bob: (0.266 / 1.943) * 10 = 1.37 TAO

-   Charlie: (0.790 / 1.943) * 10 = 4.07 TAO

### Key Insights

1.  Alice receives highest reward due to high confidence calibration

2.  Charlie gets timeliness bonus but lower calibration score

3.  Bob penalized heavily for incorrect prediction despite decent timeliness

4.  Novelty scores differentiate similar correct predictions

Example 2: Calibration Gaming Detection
---------------------------------------

### Scenario

Miner David games the system by always using extreme confidence scores.

#### David's Strategy:

-   Always predicts risk with 0.95 confidence

-   Actually correct 70% of the time

-   Submits quickly to get timeliness bonus

#### Over 10 predictions:

Predictions: All risk=0.95 confidence
Outcomes: 7 correct, 3 incorrect
Empirical accuracy: 0.70

### Score Analysis

#### Individual Prediction Scores

For a correct prediction:

-   Accuracy: 1.0

-   Calibration: 1 - |0.95 - 1.0| = 0.95

-   Timeliness: 0.95 (assumed)

-   Novelty: 0.10 (assumed)

-   Composite: (1.0*0.4) + (0.95*0.3) + (0.95*0.2) + (0.10*0.1) = 0.875

For an incorrect prediction:

-   Accuracy: 0.0

-   Calibration: 1 - |0.95 - 0.0| = 0.05

-   Timeliness: 0.95

-   Novelty: 0.0 (incorrect)

-   Composite: (0.0*0.4) + (0.05*0.3) + (0.95*0.2) + (0.0*0.1) = 0.205

#### Historical Calibration Penalty

After 10 predictions, David's calibration history shows:

-   Average calibration error: |0.95 - 0.70| = 0.25

-   Calibration score reduced by historical error: 1 - 0.25 = 0.75

Applied as multiplier to future calibration scores:\
Future calibration = individual_calibration * historical_calibration

For next correct prediction:

-   Raw calibration: 0.95

-   Adjusted: 0.95 * 0.75 = 0.7125

-   New composite: (1.0*0.4) + (0.7125*0.3) + (0.95*0.2) + (0.10*0.1) = 0.77375

#### Impact on Rewards

Without calibration penalty: Average score ~0.875\
With calibration penalty: Average score ~0.774\
Reward reduction: ~11.5%

### Key Insights

1.  Systematic overconfidence is detected through historical calibration

2.  Penalties increase with more evidence of poor calibration

3.  Miners are incentivized to be honest about uncertainty

4.  Gaming strategy becomes less profitable over time

Example 3: Herd Behavior and Novelty Rewards
--------------------------------------------

### Scenario

10 miners predict on a complex DeFi protocol. 9 miners follow consensus, 1 miner has unique insight.

#### Predictions:

Consensus (9 miners):
- Median risk score: 0.35 (predict no risk)
- Median confidence: 0.65
- All similar explanations focusing on TVL

Outlier (Eve):
- Risk score: 0.85 (predicts risk)
- Confidence: 0.75
- Explanation: Identifies specific oracle manipulation vulnerability
- Key evidence: 3 specific transactions showing testing

### Outcome

Risk materialized: YES (oracle manipulation attack)

### Score Calculation

#### Consensus Miners (representative)

Accuracy: 0.0 (all incorrect)\
Calibration: 1 - |0.65 - 0.0| = 0.35\
Timeliness: 0.90 (average)\
Novelty: 0.0 (incorrect)\
Composite: 0.0*0.4 + 0.35*0.3 + 0.90*0.2 + 0.0*0.1 = 0.285

#### Eve (Outlier)

Accuracy: 1.0 (correct)\
Calibration: 1 - |0.75 - 1.0| = 0.75\
Timeliness: 0.85 (slightly delayed due to deeper analysis)

Novelty calculation:

-   Divergence from consensus: (|0.85-0.35| + |0.75-0.65|)/2 = 0.30

-   Novelty score: min(0.30 * 2.0, 1.0) = 0.60

-   Evidence bonus: 3 strong evidence points → novelty * 1.1 = 0.66

Composite: 1.0*0.4 + 0.75*0.3 + 0.85*0.2 + 0.66*0.1 = 0.876

### Reward Distribution

Total rewards: 100 TAO (10 miners)\
Consensus miners total score: 9 * 0.285 = 2.565\
Eve score: 0.876\
Total score: 3.441

Rewards:

-   Each consensus miner: (0.285/3.441)*100/9 = 0.92 TAO

-   Eve: (0.876/3.441)*100 = 25.46 TAO

### Key Insights

1.  Eve receives 27x more reward than consensus miners

2.  Novelty rewards provide strong incentive for independent analysis

3.  Herd behavior is heavily penalized when wrong

4.  Evidence quality boosts novelty scores

Example 4: Stake-Based Multipliers
----------------------------------

### Scenario

Three miners with different stake levels make identical correct predictions.

#### Miner Details:

Frank: Stake = 10 TAO (new miner)
Grace: Stake = 100 TAO (established)
Henry: Stake = 1000 TAO (whale)
Median stake: 100 TAO

#### Prediction (all identical):

-   Risk score: 0.80

-   Confidence: 0.85

-   Timeliness: 0.90

-   Novelty: 0.20

-   Base composite score: 0.820

### Stake Multiplier Calculation

Formula: M = 1 + ln(1 + stake/median_stake)\
Cap: M_max = 2.0

Frank: 1 + ln(1 + 10/100) = 1 + ln(1.1) = 1.095\
Grace: 1 + ln(1 + 100/100) = 1 + ln(2) = 1.693\
Henry: 1 + ln(1 + 1000/100) = 1 + ln(11) = 3.398 → Capped at 2.0

### Final Scores

Frank: 0.820 * 1.095 = 0.898\
Grace: 0.820 * 1.693 = 1.388\
Henry: 0.820 * 2.000 = 1.640

### Reward Distribution

Total rewards: 30 TAO\
Total weighted score: 0.898 + 1.388 + 1.640 = 3.926

Rewards:

-   Frank: (0.898/3.926)*30 = 6.86 TAO

-   Grace: (1.388/3.926)*30 = 10.61 TAO

-   Henry: (1.640/3.926)*30 = 12.53 TAO

### Key Insights

1.  Stake multipliers provide Sybil resistance

2.  Logarithmic scaling prevents whale dominance

3.  Cap at 2.0 ensures fair competition

4.  New miners can still earn meaningful rewards

Example 5: Time Decay and Historical Performance
------------------------------------------------

### Scenario

Miner performance over 5 epochs.

#### Miner Irene:

Epoch 1: Score 0.85 (recent)
Epoch 2: Score 0.90
Epoch 3: Score 0.70
Epoch 4: Score 0.95
Epoch 5: Score 0.80 (current)

### Historical Score Calculation

Decay factor: λ = 0.95 per epoch\
Current weight: α = 0.7\
Historical weight: 1-α = 0.3

Decayed historical scores:

-   Epoch 5: 0.80 * 0.95^0 = 0.800 (current)

-   Epoch 4: 0.95 * 0.95^1 = 0.902

-   Epoch 3: 0.70 * 0.95^2 = 0.631

-   Epoch 2: 0.90 * 0.95^3 = 0.771

-   Epoch 1: 0.85 * 0.95^4 = 0.692

Weighted historical average:\
Sum of weights: 0.95^0 + 0.95^1 + 0.95^2 + 0.95^3 + 0.95^4 = 4.524\
Weighted sum: 0.800 + 0.902 + 0.631 + 0.771 + 0.692 = 3.796\
Historical average: 3.796 / 4.524 = 0.839

### Effective Score

Effective = α * current + (1-α) * historical\
= 0.7 * 0.80 + 0.3 * 0.839 = 0.812

### Impact

Without historical: Reward based on 0.80\
With historical: Reward based on 0.812\
Improvement: 1.5%

### Key Insights

1.  Historical performance provides stability

2.  Recent performance weighted more heavily

3.  Protects against temporary bad luck

4.  Rewards consistency over time

Example 6: Adversarial Scenario - Copycat Detection
---------------------------------------------------

### Scenario

Two colluding miners: Jack (skilled) and Kate (copycat).

#### Jack (skilled miner):

-   Analyzes properly

-   Submits at time T

-   Score: 0.85, Confidence: 0.80

#### Kate (copycat):

-   Waits for Jack's submission

-   Copies prediction with slight variation

-   Submits at T+5 minutes

-   Score: 0.84, Confidence: 0.79

-   Explanation: Similar but reworded

### Detection Mechanisms

#### 1\. Similarity Detection

-   Text similarity (explanation): 85% match

-   Score similarity: |0.85-0.84| = 0.01

-   Confidence similarity: |0.80-0.79| = 0.01

-   Combined similarity: High (>80% threshold)

#### 2\. Timing Analysis

-   Kate always submits shortly after Jack

-   Pattern detected over multiple queries

-   Submission delay consistently 2-10 minutes

#### 3\. Cross-Validator Comparison

-   Other validators notice identical patterns

-   Network-wide copy detection activated

### Penalty Application

First offense: Warning\
Second offense: Scores reduced by 20%\
Third offense: Scores reduced by 50%\
Fourth offense: Temporary suspension

Kate's penalties:

-   Similarity penalty: Score * 0.8 = 0.672

-   Timing pattern penalty: Additional * 0.9 = 0.605

-   Final effective score: 0.605 (vs original 0.84)

### Key Insights

1.  Multiple detection mechanisms work in concert

2.  Penalties escalate with repeated offenses

3.  Legitimate similar predictions are protected (need different timing/evidence)

4.  Copycat strategy becomes unprofitable quickly

Example 7: Economic Sustainability Analysis
-------------------------------------------

### Scenario

Network with 500 miners, 50 validators over 1 year.

#### Annual Metrics:

Total queries: 500,000
Total predictions: 10,000,000
Average prediction accuracy: 72%
Total value protected: $2.5B
Average loss prevented per correct prediction: $25,000

#### Cost Structure:

TAO emissions: 1,000,000 TAO/year
TAO price: $20
Total emission value: $20M
Infrastructure costs: $5M
Total cost: $25M

#### Value Analysis:

Value of prevented losses: $2.5B * 0.72 (accuracy) * 0.5 (attribution) = $900M
Cost-benefit ratio: $900M / $25M = 36:1
ROI: 3500%

#### Miner Economics:

Average miner rewards: 1,000,000 TAO / 500 miners = 2,000 TAO/year
Value: 2,000 * $20 = $40,000/year
Miner costs (compute, data): ~$10,000/year
Miner profit: ~$30,000/year

#### Validator Economics:

Validator rewards: 300,000 TAO / 50 validators = 6,000 TAO/year
Value: 6,000 * $20 = $120,000/year
Validator costs: ~$20,000/year
Validator profit: ~$100,000/year

### Sustainability Insights

1.  Network generates 36x more value than costs

2.  Miner and validator economics are attractive

3.  System scales efficiently with network growth

4.  TAO price appreciation improves economics further

Example 8: Parameter Sensitivity Analysis
-----------------------------------------

### Testing Scoring Weight Variations

#### Base Weights (A0.4, C0.3, T0.2, N0.1)

-   Network accuracy: 72%

-   Reward Gini: 0.45

-   Miner satisfaction: 85%

#### Variation 1: Higher Accuracy Weight (A0.5, C0.25, T0.15, N0.1)

-   Network accuracy: 74% (+2%)

-   Reward Gini: 0.48 (+0.03)

-   Miner satisfaction: 82% (-3%)

-   Effect: Better accuracy but less fair rewards

#### Variation 2: Higher Calibration Weight (A0.3, C0.4, T0.2, N0.1)

-   Network accuracy: 71% (-1%)

-   Reward Gini: 0.42 (-0.03)

-   Miner satisfaction: 88% (+3%)

-   Effect: Better calibration, fairer rewards

#### Variation 3: Higher Novelty Weight (A0.35, C0.3, T0.2, N0.15)

-   Network accuracy: 73% (+1%)

-   Reward Gini: 0.50 (+0.05)

-   Miner satisfaction: 80% (-5%)

-   Effect: More diverse predictions but riskier

### Optimal Range Found:

Accuracy weight: 0.35-0.45
Calibration weight: 0.25-0.35
Timeliness weight: 0.15-0.25
Novelty weight: 0.08-0.12

Example 9: Network Growth Simulation
------------------------------------

### Phase 1: Early Network (Months 1-3)

Miners: 50
Validators: 10
Daily queries: 100
Accuracy: 65%
Rewards per miner: 50 TAO/month
Key challenge: Building prediction history

### Phase 2: Growth (Months 4-9)

Miners: 200
Validators: 25
Daily queries: 500
Accuracy: 70%
Rewards per miner: 75 TAO/month
Key development: Specialization emerges

### Phase 3: Maturity (Months 10-18)

Miners: 500
Validators: 50
Daily queries: 2000
Accuracy: 75%
Rewards per miner: 100 TAO/month
Key feature: Network effects strong

### Phase 4: Ecosystem (Months 19+)

Miners: 1000+
Validators: 100+
Daily queries: 5000+
Accuracy: 78%+
Rewards per miner: 150+ TAO/month
Key achievement: Market standard

### Growth Insights

1.  Accuracy improves with more data and competition

2.  Rewards increase with network value

3.  Specialization reduces query overlap

4.  Network effects create barriers to entry

Example 10: Extreme Case - Black Swan Event
-------------------------------------------

### Scenario

Unexpected protocol failure affecting 100+ addresses simultaneously.

#### Network Response:

Hour 0-1: First miners detect anomaly
Hour 1-2: Risk scores spike across network
Hour 2-4: Validators prioritize affected addresses
Hour 4-8: Widespread warnings issued
Hour 8-24: Most at-risk funds moved to safety

#### Impact Metrics:

Addresses warned: 150
Funds at risk: $500M
Funds protected: $400M (80%)
Losses still occurred: $100M (20%)
Average warning lead time: 6 hours

#### Reward Implications:

Special bonus pool: 50,000 TAO
Top 10 miners (early detectors): 20,000 TAO
Next 40 miners: 25,000 TAO
Remaining miners: 5,000 TAO

#### System Stress Test:

Query volume: 10x normal
Response times: 2x normal
Scoring backlog: Minimal (handled)
Outcome resolution: Delayed by 48 hours
Network stability: Maintained

### Key Insights

1.  System scales under extreme load

2.  Early detection heavily rewarded

3.  Collective intelligence provides robustness

4.  Emergency protocols function as designed

Summary of Reward Dynamics Principles
-------------------------------------

### 1\. Multi-Dimensional Scoring

-   No single metric determines success

-   Balance between accuracy, calibration, timeliness, novelty

-   Prevents gaming any one dimension

### 2\. Progressive Penalties

-   First offenses receive warnings

-   Repeated gaming receives escalating penalties

-   Legitimate mistakes are forgiven

### 3\. Historical Context

-   Recent performance weighted more heavily

-   Consistency rewarded over volatility

-   Protects against temporary issues

### 4\. Stake-Based Participation

-   Minimum stake prevents Sybil attacks

-   Logarithmic scaling prevents whale dominance

-   Caps ensure fair competition

### 5\. Anti-Herd Incentives

-   Novelty rewards correct divergence

-   Copying detected and penalized

-   Independent thinking valued

### 6\. Economic Sustainability

-   Value generated >> costs

-   Miner/validator economics attractive

-   Scales efficiently with growth

These examples demonstrate that the SN DeltaRisk reward system creates strong incentives for genuine intelligence production while being resilient to various forms of gaming and adversarial behavior. The multi-faceted approach ensures that the network rewards the right behaviors for long-term security and value creation.