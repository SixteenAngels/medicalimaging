"""Final phase 3 disposition audit; candidate evidence is not clinical approval."""
import json
from collections import Counter
from pathlib import Path

def audit(rows,anatomy):
    valid={r for group in anatomy["groups"].values() for r in group}
    seen=set();counts=Counter();regions=Counter();systemic=Counter()
    for row in rows:
        key=row["class_id"]
        if key in seen:raise ValueError("Duplicate concept")
        seen.add(key)
        candidates=set(row["candidate_regions"])
        categories={x["region"] for x in row.get("systemic_candidates",[])}
        if not (candidates|categories)<=valid:raise ValueError("Unknown region")
        if row.get("training_enabled"):raise ValueError("Unreviewed concept enabled")
        regions.update(candidates);systemic.update(categories)
        status="anatomical_candidate" if candidates else "systemic_candidate_only" if categories else "insufficient_evidence"
        counts[status]+=1
        yield dict(row,disposition=status,imaging_eligibility="not_assessed",training_enabled=False)
    print("Phase 3 disposition:",json.dumps({"total":len(seen),"counts":dict(counts),"anatomical_regions":len(regions),"category_coverage":len(set(regions)|set(systemic)),"missing_categories":sorted(valid-set(regions)-set(systemic)),"clinical_approval":0}))

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    for n in ("registry","anatomy","output"):p.add_argument(n,type=Path)
    a=p.parse_args()
    with a.registry.open() as f,a.output.open("x") as out:
        for row in audit((json.loads(l) for l in f if l.strip()),json.loads(a.anatomy.read_text())):out.write(json.dumps(row)+"\n")
