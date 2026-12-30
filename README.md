# FactoryTwin | Industrial Data Platform

An event-time machine telemetry demo with digital twin snapshots, rolling features, late-event handling and maintenance review signals.

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB)
![Local demo](https://img.shields.io/badge/demo-local-238636)
![Data](https://img.shields.io/badge/data-synthetic-blue)

An independent, AI-assisted engineering portfolio project. It uses synthetic data only and is not a production deployment or a former employer's code.

## What it demonstrates

- Generate reproducible synthetic device telemetry and fault scenarios.
- Validate telemetry, detect retries and conflicting event IDs, and flag late readings.
- Maintain per-machine digital twin state, rolling sensor averages, and downtime counts.
- Rebuild state in event-time order from retained valid events and produce a maintenance risk indicator.

## Architecture

```mermaid
flowchart LR
    A[Sensor simulator] --> B[Telemetry validation]
    B --> C[Event journal]
    B --> Q[Quarantine]
    C --> D[Event-time twin reducer]
    D --> E[Rolling features]
    E --> F[Maintenance review signals]
    C --> G[Replay]
    G --> D
```

## Run it locally

Requires Python 3.11 or newer. No credentials, paid cloud services or third-party packages are required.

```bash
python -m factorytwin --input data/telemetry.jsonl --output output
```

Windows users can substitute `py -3` for `python`. Commands run from the repository root. Generated files are written to `output/` by default and ignored by Git.

## Verify

```bash
python -m unittest discover -s tests -v
python -m compileall -q factorytwin
```

The included CI workflow is configured to test Python 3.11 and 3.12 on Ubuntu. It has not run on GitHub yet. The included container is an optional packaging path; it has not been built or deployed in this workspace.

## Optional container usage

```bash
docker build -t local-portfolio-demo .
docker run --rm local-portfolio-demo
```

The container writes outputs inside its own filesystem and prints the report. Use the Python commands above if you want to inspect the generated local files.

## Directory guide

| Path | Purpose |
| --- | --- |
| `factorytwin/` | Application source and entry point |
| `tests/` | Automated regression tests |
| `data/` | Synthetic example inputs |
| `docs/` | Architecture, trade-offs and runbook |
| `.github/workflows/ci.yml` | GitHub Actions checks |
| `Dockerfile` | Local container packaging |

## Scope and limitations

This implements a deterministic local event replay, not a live industrial control system. Risk is a transparent threshold-based indicator, not a trained predictive model or guaranteed failure prediction. There is no safety-critical actuation. Do not connect the demo to real equipment.

## Enterprise extension (design only)

Stream signed device events via MQTT or Kafka, use Spark Structured Streaming windows, Delta Lake for telemetry history, model registry and validated feature pipelines for predictive maintenance. Real deployments need calibrated thresholds, equipment-specific data and safety reviews.

See [architecture notes](docs/architecture.md) and [operations runbook](docs/runbook.md) before adapting the demo to other environments.

## Data contract and example output

See [data contract](docs/data-contract.md) and [example report](docs/example-report.json) for the synthetic input schema and a verified local run.
