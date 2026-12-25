"""Independent research metadata acceptance, including unresolved rule accounting."""
import json
from pathlib import Path
from collections import Counter
from ontology.phase34_acceptance import load
from ontology.validate_phase4 import validate

def audit(root,config):
    source=load(root/"registry.jsonl")
    mapped=load(root/"phase4-modalities.jsonl")
    anatomy=load(root/"phase3-final.jsonl")
    taxonomy=json.loads((config/"modalities.json").read_text())
    protocols=json.loads((config/"imaging_protocols.json").read_text())
    metadata=validate(taxonomy,protocols)
    index={m["id"]:m for m in taxonomy["modalities"]}
    if not source or set(source)!=set(mapped) or set(source)!=set(anatomy):raise ValueError("Incomplete registry")
    pairs=0;unmapped=0
    for key,row in mapped.items():
        if row["training_enabled"]:raise ValueError("Unexpected training authorization")
        seen=set()
        for c in row["modality_candidates"]:
            pair=(c["region"],c["modality_id"])
            if pair in seen or pair[0] not in anatomy[key]["candidate_regions"] or pair[1] not in index:raise ValueError("Invalid candidate")
            seen.add(pair)
            if not set(c["supported_dimensions"])<=set(index[pair[1]]["dimensions"]):raise ValueError("Invalid dimensions")
        pairs+=len(seen)
        unmapped+=not seen
    rules=json.loads((root/"disease-modality-rules.json").read_text())
    indications=json.loads((root/"imaging-indications.json").read_text())
    unresolved=[]
    for kind,rows in (("rule",rules),("indication",indications)):
        for r in rows:
            if r["training_enabled"]:raise ValueError("Unexpected approval")
            if r["match_status"]=="unique":
                if r["class_id"] not in source:raise ValueError("Unknown concept")
            else:unresolved.append({"kind":kind,**r})
    report={"engineering_accounting_passed":True,"concepts":len(source),"candidate_pairs":pairs,"unmapped_concepts":unmapped,"metadata":metadata,"rules":dict(Counter(r["match_status"] for r in rules)),"indications":dict(Counter(r["match_status"] for r in indications)),"clinical_validation_complete":False}
    (root/"phase4-acceptance.json").write_text(json.dumps(report,indent=2))
    (root/"phase4-unresolved-rules.json").write_text(json.dumps(unresolved,indent=2))
    return report
if __name__=="__main__":
    import sys
    print("Phase 4 independent acceptance:",json.dumps(audit(Path(sys.argv[1]),Path(sys.argv[2]))))
