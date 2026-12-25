"""Research acquisition and fusion compatibility; never prescribe clinical scans."""
import json
from pathlib import Path
def build(tasks,protocols):
    for row in tasks:
        candidates=[p for p in protocols["protocols"] if p["modality"]==row["modality_id"] and set(p["dimensions"])&set(row["candidate_dimensions"])]
        yield {**row,"protocol_candidates":[p["id"] for p in candidates],"contrast_options":sorted({c for p in candidates for c in p["contrast"]}),"contrast_requirement":"not_assessed","protocol_review":"pending","training_enabled":False}
def fusion(inputs):
    """Select research fusion representation only from explicit paired acquisition metadata."""
    if len(inputs)<2:return {"eligible":False,"reason":"multiple_inputs_required"}
    for key in ("patient_id","encounter_id","split"):
        values={r.get(key) for r in inputs}
        if None in values or "" in values or len(values)!=1:return {"eligible":False,"reason":"incompatible_"+key}
    if len({r.get("modality_id") for r in inputs if r.get("modality_id")})<2:return {"eligible":False,"reason":"distinct_modalities_required"}
    if any(not r.get("representation") for r in inputs):return {"eligible":False,"reason":"missing_representation"}
    aligned=all(r.get("registration_verified") is True for r in inputs)
    frames={r.get("reference_frame") for r in inputs}
    spatial=aligned and len(frames)==1 and None not in frames and "" not in frames and all(r["representation"]=="3D" for r in inputs)
    return {"eligible":True,"candidate_strategy":"registered_spatial_fusion" if spatial else "late_feature_fusion","training_enabled":False,"clinical_review":"pending"}
if __name__=="__main__":
    import sys
    a,b,c=map(Path,sys.argv[1:])
    with c.open("x") as f:json.dump(list(build(json.loads(a.read_text()),json.loads(b.read_text()))),f,indent=2)
