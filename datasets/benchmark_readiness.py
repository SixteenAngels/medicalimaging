"""Fail-closed readiness assessment; benchmark indices are not patient identifiers."""
import csv,json
from pathlib import Path
from collections import defaultdict
def assess(manifest,root):
    patients=defaultdict(set);missing=0;count=0;paths=set()
    with manifest.open(newline="") as f:
        for r in csv.DictReader(f):
            count+=1
            p=(root/r["image_path"]).resolve()
            if not p.is_relative_to(root.resolve()) or not p.is_file() or p in paths:raise ValueError("Invalid or duplicate image path")
            paths.add(p)
            if r["split"] not in ("train","val","test"):raise ValueError("Invalid split")
            patient=r.get("patient_id","").strip()
            if not patient:missing+=1
            else:patients[patient].add(r["split"])
    crossing=sum(len(s)>1 for s in patients.values())
    return {"samples":count,"missing_patient_ids":missing,"cross_split_patients":crossing,"patient_id_check_passed":bool(count and not missing and not crossing),"patient_split_verified":False,"training_enabled":False,"review_required":["patient_identity_provenance","license","clinical_labels","source_overlap"]}
if __name__=="__main__":
    import sys
    print(json.dumps(assess(Path(sys.argv[1]),Path(sys.argv[2])),indent=2))
