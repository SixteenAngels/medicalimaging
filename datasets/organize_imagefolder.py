"""Organize verified single-label images into ImageFolder-compatible splits.
CSV columns: image_path,patient_id,label,split. Splits must be supplied,
not inferred. Only deidentified, authorized images should be used.
"""
import argparse
import csv
import hashlib
import shutil
from pathlib import Path

def safe_label(s):
    if not s or s in (".", "..") or any(c in s for c in '/\\:') or s.strip() != s:
        raise ValueError("Unsafe class label")
    return s

def plan(manifest, source):
    patients, hashes, entries = {}, {}, []
    classes = {s: set() for s in ("train", "val", "test")}
    with manifest.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            split, patient, label = row["split"], row["patient_id"].strip(), safe_label(row["label"])
            if split not in classes or not patient:
                raise ValueError("Invalid split or missing patient ID")
            if patients.setdefault(patient, split) != split:
                raise ValueError("Patient leakage across splits")
            path = (source / row["image_path"]).resolve()
            if source.resolve() not in path.parents or not path.is_file():
                raise ValueError("Invalid source path")
            if path.suffix.lower() not in (".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"):
                raise ValueError("Unsupported image format; preprocess separately")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if digest in hashes:
                if hashes[digest] != (split, label):
                    raise ValueError("Duplicate image with conflicting split or label")
                continue
            hashes[digest] = (split, label)
            classes[split].add(label)
            entries.append((path, Path(split) / label / (digest + path.suffix.lower())))
    if not classes["train"] or any(v != classes["train"] for v in classes.values()):
        raise ValueError("All splits must contain the same nonempty class set")
    return entries

def main():
    p = argparse.ArgumentParser()
    for name in ("manifest", "source", "output"):
        p.add_argument(name, type=Path)
    p.add_argument("--apply", action="store_true")
    a = p.parse_args()
    entries = plan(a.manifest, a.source)
    print("Validated unique images:", len(entries))
    if not a.apply:
        return
    if a.output.exists():
        raise ValueError("Output must be a new directory")
    for src, rel in entries:
        dst = a.output / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)

if __name__ == "__main__":
    main()
