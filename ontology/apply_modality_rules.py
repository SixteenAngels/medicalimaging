"""Resolve curated research candidates by unique preferred name or exact ontology synonym."""
import json
from collections import defaultdict,Counter
from pathlib import Path
from ontology.reconcile_seeds import reconcile

def apply(records,rules,taxonomy):
    records=list(records)
    matches={r["name"]:r for r in reconcile(rules["rules"],records)}
    names=defaultdict(list)
    valid={m["id"] for m in taxonomy["modalities"]}
    for row in records:names[row["name"].strip().casefold()].append(row["class_id"])
    seen=set()
    for rule in rules["rules"]:
        name=rule["name"].strip().casefold()
        if name in seen:raise ValueError("Duplicate rule")
        seen.add(name)
        if not set(rule["modalities"])<=valid:raise ValueError("Unknown modality")
        ids=matches[rule["name"]]["candidate_ontology_ids"]
        yield {"rule_name":rule["name"],"class_id":ids[0] if len(ids)==1 else None,"candidate_ids":ids,"match_status":"unique" if len(ids)==1 else "ambiguous" if ids else "unmatched","modality_ids":rule["modalities"],"review_status":"pending","training_enabled":False}

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    for n in ("registry","rules","taxonomy","output"):p.add_argument(n,type=Path)
    a=p.parse_args()
    with a.registry.open() as f:
        rows=list(apply((json.loads(l) for l in f if l.strip()),json.loads(a.rules.read_text()),json.loads(a.taxonomy.read_text())))
    with a.output.open("x") as f:json.dump(rows,f,indent=2)
    print("Disease modality rule audit:",dict(Counter(r["match_status"] for r in rows)))
