"""Merge direct and inherited candidate evidence; retain unresolved concepts."""
import json
from pathlib import Path
from collections import Counter

def merge(ledger,direct,anatomy):
    valid={r for group in anatomy["groups"].values() for r in group}
    index={r["class_id"]:r for r in direct}
    if len(index)!=len(direct):raise ValueError("Duplicate direct concept")
    seen=set();counts=Counter();regions=Counter();out=[]
    for row in ledger:
        key=row["class_id"]
        if key in seen:raise ValueError("Duplicate ledger concept")
        seen.add(key)
        d=index.get(key,{})
        a=set(row["anatomical_regions"]);b=set(d.get("anatomical_regions",[]))
        if not (a|b)<=valid:raise ValueError("Unknown region")
        status="direct_and_inherited" if a and b else "direct_only" if b else "inherited_or_seed_only" if a else "unmapped"
        counts[status]+=1
        regions.update(a|b)
        out.append({"class_id":key,"anatomical_regions":sorted(a|b),"direct_regions":sorted(b),
            "seed_or_inherited_regions":sorted(a),"direct_evidence":d.get("evidence",[]),
            "hierarchy_evidence":row.get("evidence",[]),"unresolved_links":d.get("unresolved_links",[]),
            "mapping_status":status,"review_status":"pending" if a or b else "unmapped","training_enabled":False})
    if set(index)-seen:raise ValueError("Direct concepts missing from ledger")
    return out,{"total_concepts":len(out),"mapped_concepts":len(out)-counts["unmapped"],
        "unmapped_concepts":counts["unmapped"],"status_counts":dict(counts),
        "region_counts":dict(sorted(regions.items())),"regions_without_mappings":sorted(valid-set(regions)),
        "clinically_reviewed":0,"training_enabled":0}

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    for name in ("ledger","direct","anatomy","output","audit"):p.add_argument(name,type=Path)
    a=p.parse_args()
    with a.ledger.open() as f:ledger=[json.loads(line) for line in f if line.strip()]
    rows,audit=merge(ledger,json.loads(a.direct.read_text()),json.loads(a.anatomy.read_text()))
    with a.output.open("x") as f:
        for row in rows:f.write(json.dumps(row)+"\n")
    with a.audit.open("x") as f:json.dump(audit,f,indent=2)
    print(json.dumps(audit))
