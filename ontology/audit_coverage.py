"""Audit anatomical seed coverage and ontology reconciliation without enabling training."""
import argparse
import json
from collections import Counter
from pathlib import Path

def audit(anatomy, seeds, reconciliation):
    groups=anatomy["groups"]
    regions={region for values in groups.values() for region in values}
    counts=Counter(row["region"] for row in seeds)
    keys=[(row["region"],row["name"].casefold().strip()) for row in seeds]
    if len(keys)!=len(set(keys)):
        raise ValueError("Duplicate anatomical seed")
    matches=Counter(row["match_status"] for row in reconciliation)
    if len(seeds)!=len(reconciliation):
        raise ValueError("Reconciliation row count mismatch")
    return {"seed_count":len(seeds),"defined_regions":len(regions),
            "covered_regions":len(regions & counts.keys()),
            "missing_regions":sorted(regions-counts.keys()),
            "unknown_regions":sorted(counts.keys()-regions),
            "region_counts":dict(sorted(counts.items())),
            "match_counts":dict(matches),"training_enabled":False}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for name in ("anatomy","seeds","reconciliation","output"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    result=audit(*(json.loads(path.read_text(encoding="utf-8")) for path in (a.anatomy,a.seeds,a.reconciliation)))
    a.output.write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps(result,indent=2))
