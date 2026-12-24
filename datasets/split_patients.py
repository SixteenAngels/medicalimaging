"""Assign deterministic patient-grouped splits to a CSV manifest.
Existing split assignments are rejected rather than silently replaced.
Review class coverage before training; this is not stratified splitting.
"""
import argparse
import csv
import hashlib
from pathlib import Path

def assign(rows, seed="novaris-v1"):
    for row in rows:
        patient = row.get("patient_id", "").strip()
        if not patient:
            raise ValueError("Missing patient grouping identifier")
        if row.get("split", "").strip():
            raise ValueError("Existing split assignment")
        digest = hashlib.sha256((seed + "\0" + patient).encode()).digest()
        value = int.from_bytes(digest[:8], "big") / 2**64
        yield {**row, "split": "train" if value < .7 else "val" if value < .85 else "test"}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("input", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--seed", default="novaris-v1")
    a = p.parse_args()
    with a.input.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fields = list(reader.fieldnames or [])
        rows = list(assign(reader, a.seed))
    if not rows:
        raise ValueError("Empty manifest")
    if "split" not in fields:
        fields.append("split")
    with a.output.open("x", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

if __name__ == "__main__":
    main()
