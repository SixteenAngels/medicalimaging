"""Validate multilabel CSV manifests with explicit positive/negative/unknown labels.
Columns: image_path,patient_id,split,labels_json.
labels_json maps stable class IDs to 1, 0 or null. Missing labels are unknown.
"""
import csv
import json
import hashlib
from pathlib import Path

def validate(manifest, root, class_ids):
    root = Path(root).resolve()
    classes = set(class_ids)
    patients, images = {}, {}
    coverage = {s: {c: [0, 0] for c in classes} for s in ("train", "val", "test")}
    with Path(manifest).open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            split, patient = row["split"], row["patient_id"].strip()
            if split not in coverage or not patient:
                raise ValueError("Invalid split or patient")
            if patients.setdefault(patient, split) != split:
                raise ValueError("Patient leakage")
            path = (root / row["image_path"]).resolve()
            if root not in path.parents or not path.is_file():
                raise ValueError("Invalid image path")
            labels = json.loads(row["labels_json"])
            if not isinstance(labels, dict) or not labels or set(labels) - classes:
                raise ValueError("Invalid class mapping")
            if any(v is not None and (type(v) is not int or v not in (0, 1)) for v in labels.values()):
                raise ValueError("Labels must be 0, 1 or null")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if digest in images:
                raise ValueError("Duplicate image: " + digest)
            images[digest] = split
            for key, value in labels.items():
                if value is not None:
                    coverage[split][key][value] += 1
    if not images:
        raise ValueError("Empty manifest")
    return {"images": len(images), "patients": len(patients), "coverage": coverage,
            "missing_binary_support": [{"split": s, "class_id": c} for s, counts in coverage.items()
                                       for c, values in counts.items() if min(values) == 0]}
