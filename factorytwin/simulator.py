import random
import json
from datetime import datetime,timedelta,timezone

def generate(seed=17,steps=8):
    rng=random.Random(seed)
    start=datetime(2026,1,1,tzinfo=timezone.utc)
    records=[]
    for step in range(steps):
        for machine in ("press-01","motor-02"):
            fault=machine=="motor-02" and step>=max(0,steps-3)
            records.append({"event_id":f"{machine}-{step}","machine_id":machine,
                "timestamp":(start+timedelta(seconds=10*step)).isoformat(),
                "temperature_c":round((88 if fault else 61)+rng.uniform(-2,2),2),
                "vibration_mm_s":round((6 if fault else 1.5)+rng.uniform(-.3,.3),2),
                "status":"stopped" if fault and step==steps-1 else "running"})
    if len(records)>4:
        records[1],records[4]=records[4],records[1]  # intentional out-of-order event
        records.append(dict(records[0]))           # intentional retry
    return records

def json_lines(records):
    return "".join(json.dumps(r)+"\n" for r in records)
