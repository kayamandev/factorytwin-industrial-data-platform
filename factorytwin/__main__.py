import argparse
import json
from pathlib import Path
from .simulator import generate,json_lines
from .twin import journal,rebuild

def main():
    p=argparse.ArgumentParser(description="FactoryTwin synthetic telemetry replay")
    p.add_argument("--input",type=Path,default=Path("data/telemetry.jsonl"))
    p.add_argument("--output",type=Path,default=Path("output"))
    p.add_argument("--generate",type=int,help="Generate this many steps per machine")
    p.add_argument("--seed",type=int,default=17)
    args=p.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    if args.generate is not None:
        if not 1<=args.generate<=100000:
            p.error("generate must be between 1 and 100000")
        source=json_lines(generate(args.seed,args.generate))
        (args.output/"generated.jsonl").write_text(source)
    else:
        source=args.input.read_text()
    records,counts,dead=journal(source.splitlines())
    report={"ingestion":counts,"quarantine":dead,"twins":rebuild(records)}
    (args.output/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    (args.output/"journal.jsonl").write_text(json_lines(records))
    print(json.dumps(report,indent=2))
if __name__=="__main__":
    main()
