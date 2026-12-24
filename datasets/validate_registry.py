"""Validate dataset registry entries before enabling supervised training."""
import json
import argparse
from pathlib import Path

def validate(row):
    errors = []
    for key in ("dataset_id", "source_url", "license", "modality", "annotation_format"):
        if not isinstance(row.get(key), str) or not row[key].strip():
            errors.append("Missing " + key)
    labels = row.get("labels")
    if not isinstance(labels, list) or not labels or any(not isinstance(x, str) or not x.strip() for x in labels):
        errors.append("Missing structured labels")
    for key in ("annotations_verified", "license_reviewed", "patient_split_verified", "clinical_reviewed"):
        if row.get(key) is not True:
            errors.append("Pending " + key)
    if row.get("task") not in ("single_label", "multi_label"):
        errors.append("Not a supported classification task")
    return errors

def main():
    p = argparse.ArgumentParser()
    p.add_argument("registry", type=Path)
    a = p.parse_args()
    rows = json.loads(a.registry.read_text(encoding="utf-8"))
    seen = set()
    for row in rows:
        key = row["dataset_id"]
        if key in seen:
            raise ValueError("Duplicate dataset: " + key)
        seen.add(key)
        errors = validate(row)
        print(json.dumps({"dataset_id": key, "eligible": not errors, "blockers": errors}))
        if errors and row.get("training_enabled"):
            raise ValueError("Ineligible dataset enabled: " + key)

if __name__ == "__main__":
    main()
