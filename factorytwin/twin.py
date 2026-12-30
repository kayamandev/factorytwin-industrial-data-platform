from collections import deque
from datetime import datetime, timezone
import hashlib
import json
import math

def parse(event):
    eid,machine=event["event_id"],event["machine_id"]
    if not isinstance(eid,str) or not eid or not isinstance(machine,str) or not machine:
        raise ValueError("invalid ID")
    time=datetime.fromisoformat(event["timestamp"].replace("Z","+00:00"))
    if time.utcoffset() is None:
        raise ValueError("missing timezone")
    temp,vibration=event["temperature_c"],event["vibration_mm_s"]
    if any(type(x) not in (int,float) or not math.isfinite(x) for x in (temp,vibration)):
        raise ValueError("invalid sensor reading")
    if not -20<=temp<=160 or not 0<=vibration<=40 or event["status"] not in ("running","stopped"):
        raise ValueError("out of range")
    return dict(event,timestamp=time.astimezone(timezone.utc).isoformat())

def journal(lines):
    records={}
    counts={"accepted":0,"duplicate":0,"conflict":0,"invalid":0,"late":0}
    dead=[]
    watermarks={}
    for number,line in enumerate(lines,1):
        if not line.strip():
            continue
        try:
            rec=parse(json.loads(line))
        except (ValueError,KeyError,TypeError,AttributeError,OverflowError):
            counts["invalid"]+=1
            dead.append({"line":number,"reason":"invalid reading"})
            continue
        digest=hashlib.sha256(json.dumps(rec,sort_keys=True,separators=(",",":")).encode()).hexdigest()
        eid=rec["event_id"]
        if eid in records:
            status="duplicate" if records[eid][0]==digest else "conflict"
            counts[status]+=1
            if status=="conflict":
                dead.append({"line":number,"reason":"event ID conflict"})
            continue
        machine=rec["machine_id"]
        key=(rec["timestamp"],eid)
        if machine in watermarks and key<watermarks[machine]:
            counts["late"]+=1
        watermarks[machine]=max(key,watermarks.get(machine,key))
        records[eid]=(digest,rec)
        counts["accepted"]+=1
    return [x[1] for x in records.values()],counts,dead

def risk(temp,vibration):
    # Demonstration thresholds, not calibrated limits for physical equipment.
    score=min(100, max(0,(temp-65)*2)+max(0,(vibration-2)*12))
    return round(score,2)

def rebuild(records,window_size=3):
    if window_size<1:
        raise ValueError("window must be positive")
    states={}
    for event in sorted(records,key=lambda x:(x["timestamp"],x["event_id"])):
        machine=event["machine_id"]
        state=states.setdefault(machine,{"window":deque(maxlen=window_size),
            "readings":0,"stopped_readings":0})
        state["window"].append((event["temperature_c"],event["vibration_mm_s"]))
        state["readings"]+=1
        state["stopped_readings"]+=event["status"]=="stopped"
        state["latest"]=event
    output=[]
    for machine,state in sorted(states.items()):
        window=state["window"]
        temp=sum(x[0] for x in window)/len(window)
        vibration=sum(x[1] for x in window)/len(window)
        score=risk(temp,vibration)
        latest=state["latest"]
        output.append({"machine_id":machine,"latest_event_at":latest["timestamp"],
            "status":latest["status"],"readings":state["readings"],
            "stopped_readings":state["stopped_readings"],
            "rolling_temperature_c":round(temp,2),"rolling_vibration_mm_s":round(vibration,2),
            "risk_score":score,"review_recommended":score>=50})
    return output
