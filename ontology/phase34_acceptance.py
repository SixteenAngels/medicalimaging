"""Audit complete registry accounting and preserve unresolved clinical review work."""
import json
from pathlib import Path
from collections import Counter

def load(path):
    rows={}
    with path.open() as f:
        for line in f:
            if not line.strip():continue
            r=json.loads(line);key=r["class_id"]
            if key in rows:raise ValueError("Duplicate "+key)
            rows[key]=r
    return rows

def audit(root):
    source=load(root/"registry.jsonl")
    anatomy=load(root/"phase3-final.jsonl")
    modalities=load(root/"phase4-modalities.jsonl")
    if set(source)!=set(anatomy) or set(source)!=set(modalities):raise ValueError("Registry coverage mismatch")
    dispositions=Counter()
    unresolved=[]
    pairs=0
    for key,row in anatomy.items():
        m=modalities[key]
        if row["training_enabled"] or m["training_enabled"]:raise ValueError("Unexpected training approval")
        dispositions[row["disposition"]]+=1
        pairs+=len(m["modality_candidates"])
        if not m["modality_candidates"]:unresolved.append({"class_id":key,"name":source[key]["name"],"reason":row["disposition"],"review_status":"pending"})
    rules=json.loads((root/"disease-modality-rules.json").read_text())
    indications=json.loads((root/"imaging-indications.json").read_text())
    result={"registry_concepts":len(source),"dispositions":dict(dispositions),"modality_pairs":pairs,"unresolved_modality_concepts":len(unresolved),"rule_matches":dict(Counter(r["match_status"] for r in rules)),"indication_matches":dict(Counter(r["match_status"] for r in indications)),"clinical_validation_complete":False,"training_authorized":False}
    (root/"phase34-acceptance.json").write_text(json.dumps(result,indent=2))
    with (root/"unresolved-modality-review.jsonl").open("w") as f:
        for row in unresolved:f.write(json.dumps(row)+"\n")
    return result

if __name__=="__main__":
    import sys
    print("Phase 3/4 acceptance:",json.dumps(audit(Path(sys.argv[1]))))
