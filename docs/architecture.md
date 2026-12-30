# Architecture and design decisions

## Data flow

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

## Core capabilities

- Generate reproducible synthetic device telemetry and fault scenarios.
- Validate telemetry, detect retries and conflicting event IDs, and flag late readings.
- Maintain per-machine digital twin state, rolling sensor averages, and downtime counts.
- Rebuild state in event-time order from retained valid events and produce a maintenance risk indicator.

## Decisions

- Keep the executable demo deterministic and local to simplify review and testing.
- Separate input validation, transformation and serving logic. Use explicit state where replay or deduplication matters.
- Use synthetic examples, never sensitive or employer-owned data.
- Store outputs in a separate generated directory so the original inputs remain unchanged.

## Scaling path (not implemented or tested)

Stream signed device events via MQTT or Kafka, use Spark Structured Streaming windows, Delta Lake for telemetry history, model registry and validated feature pipelines for predictive maintenance. Real deployments need calibrated thresholds, equipment-specific data and safety reviews.

## Constraints

This implements a deterministic local event replay, not a live industrial control system. Risk is a transparent threshold-based indicator, not a trained predictive model or guaranteed failure prediction. There is no safety-critical actuation. Do not connect the demo to real equipment.
