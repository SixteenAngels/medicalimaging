"""Generate explicit research task candidates from indication metadata, not clinical decisions."""
import json
from pathlib import Path
ROLE_TASKS={"screening":["multi_label","detection"],"initial_evaluation":["multi_label","detection"],"characterization":["single_label","multi_label","segmentation"],"confirmation":["single_label","multi_label"],"staging":["detection","segmentation","quantification"],"quantification":["segmentation","quantification"],"monitoring":["quantification","registration"],"complementary":["multi_label"],"procedure_guidance":["segmentation","registration"]}
def build(indications,taxonomy):
    index={m["id"]:m for m in taxonomy["modalities"]}
    for row in indications:
        if row["role"] not in ROLE_TASKS:raise ValueError("Unknown role")
        yield {"class_id":row["class_id"],"disease":row["disease"],"modality_id":row["modality"],"role":row["role"],"candidate_tasks":ROLE_TASKS[row["role"]],"candidate_dimensions":index[row["modality"]]["dimensions"],"contrast_requirement":"not_assessed","review_status":"pending","training_enabled":False}
if __name__=="__main__":
    import sys
    a,b,c=map(Path,sys.argv[1:])
    rows=list(build(json.loads(a.read_text()),json.loads(b.read_text())))
    with c.open("x") as f:json.dump(rows,f,indent=2)
