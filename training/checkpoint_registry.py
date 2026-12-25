"""Create disabled model registration receipts from evaluated artifacts."""
import hashlib,json
from pathlib import Path

def register(checkpoint, metadata, evaluation, output):
    required=("model_id","architecture","task","region","modality_id","representation","class_ids","dataset_id")
    if any(not metadata.get(k) for k in required):raise ValueError("Incomplete metadata")
    if len(set(metadata["class_ids"]))!=len(metadata["class_ids"]):raise ValueError("Duplicate classes")
    p=Path(checkpoint)
    h=hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda:f.read(1048576),b""):h.update(chunk)
    if not evaluation.get("metrics") or not evaluation.get("split"):raise ValueError("Evaluation required")
    receipt={**metadata,"checkpoint":str(p),"checkpoint_sha256":h.hexdigest(),"evaluation":evaluation,"evaluation_reviewed":False,"research_enabled":False,"clinical_enabled":False}
    with Path(output).open("x") as f:json.dump(receipt,f,indent=2,allow_nan=False)
    return receipt
