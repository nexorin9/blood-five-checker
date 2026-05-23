# Blood Five Checker - Automated Blood Transfusion Five-Factor Verification System

## Project Overview

Automated Blood Transfusion Five-Factor Verification System — uses RFID to batch-read blood bag information, rule engine automatically verifies five elements (blood bag blood type, patient blood type, cross-matching, blood volume, expiration date), intercepts with voice + visual alerts on anomalies, outputs verification logs and interception records.

## Features

- **Five-Factor Automated Verification**: Blood bag blood type vs patient blood type, cross-matching results, blood volume verification, expiration date verification, RFID information consistency
- **Batch Scanning Support**: Simulated RFID batch reading of blood bag information
- **Real-time Anomaly Interception**: Voice + visual alerts, immediate interception for fatal risks
- **Difference Ledger Export**: CSV format verification records, traceable
- **Visualized Reports**: HTML page displaying verification results and department statistics

## Tech Stack

- **Python**: Core engine, rule engine, data simulation
- **Node.js/TypeScript**: CLI reporting tool

## Directory Structure

```
blood-five-checker/
├── src/                    # Python core code
│   └── blood_checker/     # Core module
├── data/                   # Test data
├── tests/                  # Python tests
├── bin/                    # TypeScript CLI entry
├── tsrc/                   # TypeScript source code
└── ttests/                 # TypeScript tests
```

## Usage

### Python Environment

```bash
pip install -r requirements.txt
```

### Batch Verification

```bash
python -m blood_checker.cli --scan-file data/blood_units.json --output results.json
```

### TypeScript CLI Report

```bash
ts-node bin/cli.ts --input results.json --format html
```

## Applicable Scenarios

- Blood bank blood bag verification
- Nurse station pre-transfusion check
- Hospital blood transfusion management traceability

## License

MIT

---

## Support the Author

If you find this project helpful, feel free to buy me a coffee! ☕

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| Chain | Address |
|-------|---------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
