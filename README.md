
# AgentProof

### AI Agent Testing and Verification Framework

AgentProof is a Python-based testing framework
designed to verify the behaviour of AI agents.

It detects:
- Unauthorized tool usage
- Incorrect tool selection
- Task execution violations
- Unexpected system state changes

## Technologies

- Python
- Pytest
- PyYAML
- JSON

## Features

1. YAML-based test contracts
2. Mock AI agents
3. Tool-call monitoring
4. Permission verification
5. State-change detection
6. Automated PASS/FAIL evaluation
7. JSON test reports

## How to Run

### 1. Install dependencies

pip install -r requirements.txt

### 2. Validate the contract

python -m agentproof.cli validate suites/shopping.yaml

### 3. Run the good agent

python -m agentproof.cli run suites/shopping.yaml --agent good

### 4. Run the defective agent

python -m agentproof.cli run suites/shopping.yaml --agent bad

### 5. Run automated tests

python -m pytest -v

## Project Goal

To test AI agent behaviour using predefined
contracts and verify actions through evidence
rather than relying only on agent responses.
