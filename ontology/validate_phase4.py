"""Validate research metadata, not clinical appropriateness."""
import json
from pathlib import Path

def validate(taxonomy,protocols):
    index={m["id"]:m for m in taxonomy["modalities"]}
    seen=set()
    for p in protocols["protocols"]:
        if p["id"] in seen:raise ValueError("Duplicate protocol")
        seen.add(p["id"])
        if p["modality"] not in index:raise ValueError("Unknown modality")
        if not set(p["dimensions"])<=set(index[p["modality"]]["dimensions"]):raise ValueError("Unsupported dimension")
        if p["clinical_prescription"] or p["review_status"]!="pending":raise ValueError("Unexpected approval")
    return {"modalities":len(index),"protocols":len(seen),"tasks":len(protocols["tasks"]),"representations":len(protocols["input_representations"])}

if __name__=="__main__":
    root=Path(__file__).parent
    print("Phase 4 metadata audit:",validate(json.loads((root/"modalities.json").read_text()),json.loads((root/"imaging_protocols.json").read_text())))
