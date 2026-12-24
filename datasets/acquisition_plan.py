"""Prioritize missing anatomical coverage and unresolved dataset eligibility."""
import argparse
import json
from pathlib import Path

GATES=("annotations_verified","license_reviewed","patient_split_verified","clinical_reviewed")
def plan(coverage,registry):
    return {"missing_region_queue":[{"region":r,"action":"identify disease-labelled imaging sources"} for r in coverage["regions_without_candidates"]],
            "verification_queue":[{"dataset_id":r["dataset_id"],"source_url":r["source_url"],
            "remaining_gates":[g for g in GATES if r.get(g) is not True],
            "training_enabled":r.get("training_enabled") is True}
            for r in registry if not all(r.get(g) is True for g in GATES)]}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for name in ("coverage","registry","output"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    result=plan(json.loads(a.coverage.read_text()),json.loads(a.registry.read_text()))
    a.output.write_text(json.dumps(result,indent=2))
    print("Missing region queue:",len(result["missing_region_queue"]))
    print("Verification queue:",len(result["verification_queue"]))
