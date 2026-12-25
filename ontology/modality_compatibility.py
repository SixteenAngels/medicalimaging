"""Conservative dataset and model compatibility; no automatic clinical authorization."""
import json
from pathlib import Path

def compatible(dataset,model):
    required=("modality_id","representation","task")
    missing=[k for k in required if not dataset.get(k) or not model.get(k)]
    reasons=["missing:"+k for k in missing]
    reasons.extend("mismatch:"+k for k in required if k not in missing and dataset[k]!=model[k])
    if not dataset.get("class_ids") or not model.get("class_ids"):reasons.append("missing_class_ids")
    elif not set(dataset["class_ids"])<=set(model["class_ids"]):reasons.append("unsupported_classes")
    return {"metadata_compatible":not reasons,"reasons":reasons,"training_enabled":False}

def multimodal(records):
    for row in records:
        ids=sorted({m["modality_id"] for m in row["modality_candidates"]})
        if len(ids)>1:
            yield {"class_id":row["class_id"],"candidate_modality_ids":ids,"joint_acquisition_required":None,"fusion_strategy":"not_assessed","review_status":"pending","training_enabled":False}

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("registry",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args()
    with a.registry.open() as f,a.output.open("x") as out:
        for row in multimodal(json.loads(l) for l in f if l.strip()):out.write(json.dumps(row)+"\n")
