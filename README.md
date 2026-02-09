# SN DeltaRisk - A Proof of Intelligence Subnet for On Chain Risk Detection

## Overview

SN DeltaRisk is a Bittensor subnet designed to produce forward looking on chain risk intelligence. The subnet incentivizes miners to generate probabilistic assessments of security and financial risks related to smart contracts, wallets, and transactions before outcomes are known. Validators evaluate miner outputs using delayed truth revelation, ensuring that token emissions reflect real informational value rather than static heuristics or raw compute.

## Problem Statement

On chain ecosystems continue to experience significant losses due to preventable risks such as rug pulls, malicious approvals, and privileged contract behavior. Existing solutions rely heavily on static heuristics, centralized analysis, or retrospective reporting. These approaches fail to adapt to new attack patterns and provide limited transparency.

SN DeltaRisk addresses this gap by treating risk inference itself as a digital commodity, creating a decentralized system that continuously produces high quality risk intelligence through competition and incentive alignment.

## Key Components

### Miners
Generate structured risk intelligence based on limited and incomplete on chain data. Miners receive a contract address, wallet, or transaction along with a recent activity window and limited metadata. They output a structured risk assessment.

### Validators
Evaluate miner submissions over time using outcome based scoring and cross miner analysis. Validators apply a multi phase evaluation process that includes immediate plausibility checks, outcome verification, and divergence analysis.

### Consumers
Wallets, protocols, and DAOs may optionally consume this intelligence off chain for risk mitigation and decision making.

## Proof of Intelligence Framework

Miners must infer latent risk from partial information and make falsifiable predictions about future outcomes. This task cannot be solved through brute force computation or static datasets, satisfying the criteria for proof of intelligence.

## Getting Started

For detailed documentation on miner implementation, validator setup, and integration guides, please refer to the docs/ directory.

## License

This project is part of the Bittensor ecosystem and follows its licensing and contribution guidelines.