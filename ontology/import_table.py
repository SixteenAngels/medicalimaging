"""Import locally obtained, licensed ontology tables using explicit column mapping.
Supports TSV/CSV exports of NCIt, RadLex, ICD-11 and Orphanet.
Source-specific export preparation is required; no network or license bypass.
"""
import argparse
import csv
import json
from pathlib import Path

def records(reader, source, id_col, name_col):
    if not {id_col, name_col}.issubset(reader.fieldnames or []):
        raise ValueError("Required columns missing")
    seen = set()
    for row in reader:
        code, name = row[id_col].strip(), row[name_col].strip()
        if not code or not name:
            raise ValueError("Missing identifier or name")
        key = source + ":" + code.removeprefix(source + ":")
        if key in seen:
            raise ValueError("Duplicate identifier: " + key)
        seen.add(key)
        yield {"class_id": key, "name": name, "source": source,
               "source_fields": row, "concept_type": "unreviewed",
               "anatomical_regions": [], "modalities": [], "dataset_sources": [],
               "clinical_review": "pending", "training_enabled": False}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("source", choices=["NCIT", "RADLEX", "ICD11", "ORPHA", "SNOMEDCT"])
    p.add_argument("input", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--id-column", required=True)
    p.add_argument("--name-column", required=True)
    p.add_argument("--delimiter", choices=["csv", "tsv"], default="tsv")
    p.add_argument("--release", required=True)
    p.add_argument("--license", required=True)
    a = p.parse_args()
    if a.input.resolve() == a.output.resolve():
        p.error("Input and output must differ")
    with a.input.open(encoding="utf-8-sig", newline="") as f:
        rows = list(records(csv.DictReader(f, delimiter="\t" if a.delimiter == "tsv" else ","), a.source, a.id_column, a.name_column))
    if not rows:
        raise ValueError("Empty source")
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with a.output.open("w", encoding="utf-8") as f:
        for row in rows:
            row.update(source_release=a.release, source_license=a.license)
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("Imported concepts:", len(rows))

if __name__ == "__main__":
    main()
