"""Require explicit reviewed dataset and manifest binding before configured training."""
import hashlib,json
from pathlib import Path
def require_ready(config):
    registry=json.loads(Path(config["reviewed_registry"]).read_text())
    matches=[r for r in registry["datasets"] if r["dataset_id"]==config["dataset_id"]]
    if len(matches)!=1:raise ValueError("Dataset review missing or ambiguous")
    r=matches[0]
    for key in ("training_enabled","annotations_verified","license_reviewed","patient_split_verified","clinical_reviewed"):
        if r.get(key) is not True:raise ValueError("Dataset not approved: "+key)
    if r.get("task")!=config["task"] or r.get("class_ids")!=config["class_ids"]:raise ValueError("Reviewed task or class order mismatch")
    if not r.get("review_reference"):raise ValueError("Review reference missing")
    h=hashlib.sha256()
    with Path(config["manifest"]).open("rb") as f:
        for chunk in iter(lambda:f.read(1048576),b""):h.update(chunk)
    if h.hexdigest()!=r.get("manifest_sha256"):raise ValueError("Manifest differs from reviewed version")
    return r
