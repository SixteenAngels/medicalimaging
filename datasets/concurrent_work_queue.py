"""Build a read-only work queue across discovery, acquisition and training."""
import argparse,json
from pathlib import Path
from datasets.audit_coverage import audit

def plan(anatomy, candidates, receipts):
    coverage=audit(anatomy,candidates)
    acquired={r["dataset_id"]:r for r in receipts}
    result={"discovery":coverage["regions_without_disease_candidates"],"verification":[],"acquisition":[],"preprocessing":[],"training_review":[],"training":[]}
    for row in candidates:
        key=row["dataset_id"]
        receipt=acquired.get(key)
        if not receipt:
            stage="acquisition" if all(row.get(k) is True for k in ("license_reviewed","download_authorized")) and row.get("verified_artifact_url") else "verification"
        elif not receipt.get("export_verified"):
            stage="preprocessing"
        else:
            stage="training_review"
        # Actual training requires a reviewed manifest and the independent readiness gate.
        result[stage].append(key)
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("anatomy",type=Path)
    p.add_argument("registry",type=Path)
    p.add_argument("receipts",type=Path,nargs="+")
    a=p.parse_args()
    receipts=[]
    for f in a.receipts: receipts.extend(json.loads(f.read_text())["datasets"])
    print(json.dumps(plan(json.loads(a.anatomy.read_text()),json.loads(a.registry.read_text()),receipts),indent=2))
