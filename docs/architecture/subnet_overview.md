# SN DeltaRisk Subnet Architecture Overview

## System Architecture

SN DeltaRisk operates as a decentralized intelligence network built on the Bittensor protocol. The architecture consists of three primary actor classes that interact through a well defined incentive mechanism to produce forward looking risk assessments.

## Core Components

### 1. Query Engine
- Generates risk assessment tasks based on on chain activity
- Selects targets (contracts, wallets, transactions) with sufficient data but unresolved outcomes
- Distributes tasks to miners with appropriate metadata and context windows
- Maintains query diversity to prevent gaming

### 2. Miner Network
- Distributed intelligence agents specializing in risk assessment
- Receive queries with limited information about target entities
- Apply analytical models to predict future risk outcomes
- Submit structured assessments with confidence scores and explanations
- Compete based on prediction accuracy, calibration, and timeliness

### 3. Validator Network
- Evaluates miner submissions against realized outcomes
- Implements delayed truth revelation scoring mechanisms
- Maintains scoring consistency and prevents collusion
- Distributes rewards based on verified informational value

### 4. Outcome Oracle
- Monitors blockchain for resolution of predicted events
- Provides ground truth data for validator scoring
- Implements deterministic outcome resolution rules
- Maintains historical prediction-outcome pairs for calibration

## Data Flow

1. **Query Generation**: Validators identify potential risk targets with upcoming resolution events
2. **Task Distribution**: Queries are broadcast to the miner network with standardized format
3. **Miner Processing**: Miners analyze available data and submit risk assessments
4. **Initial Validation**: Validators perform immediate plausibility checks
5. **Outcome Monitoring**: System tracks relevant on chain events
6. **Delayed Scoring**: Validators evaluate predictions after outcomes materialize
7. **Reward Distribution**: TAO emissions allocated based on scoring results
8. **Network Update**: Model weights adjusted based on performance

## Technical Specifications

### Consensus Mechanism
- Weighted consensus based on historical performance
- Dynamic adjustment of miner influence based on track record
- Protection against sybil attacks through stake requirements

### Network Parameters
- Block time: 12 seconds (aligned with Bittensor mainnet)
- Query frequency: 60 queries per epoch
- Miners per query: Minimum 10, maximum 50
- Evaluation window: 1-30 days based on prediction horizon

### Security Assumptions
- Honest majority of validators
- Economic rationality of participants
- Timely outcome resolution availability
- Sufficient miner diversity

## Integration Points

### Bittensor Protocol Integration
- Utilizes Bittensor's base layer for consensus and reward distribution
- Implements custom forward and backward passes for intelligence verification
- Maintains compatibility with Bittensor wallet and stake management

### Blockchain Data Sources
- Ethereum mainnet and major L2s
- Real time mempool monitoring
- Historical transaction analysis
- Contract code and storage inspection

## Scalability Considerations

The architecture supports horizontal scaling through:
- Sharded query processing
- Parallel outcome verification
- Distributed scoring computation
- Incremental model updates

This design ensures that SN DeltaRisk can handle increasing volumes of on chain activity while maintaining prediction quality and network responsiveness.