# Input and output contract

- Telemetry JSON Lines fields: event_id, machine_id, timestamp with timezone, temperature_c, vibration_mm_s, status (running/stopped).
- Valid unique events are kept in an event journal. A late arrival is any reading with an event-time/ID key earlier than the per-machine watermark. Same ID and changed data is a conflict.
- Replay rebuilds rolling three-reading windows in timestamp and ID order. Stopped readings are counts, not duration estimates.
- Risk calculation uses illustrative temperature and vibration thresholds only.

Generate another deterministic dataset:

```bash
python -m factorytwin --generate 25 --seed 17 --output output
```
