"""Populate a local MONDO registry from an explicitly pinned release artifact."""
import argparse
import hashlib
import json
from pathlib import Path
from ontology.import_mondo import import_terms

def populate(source, output, expected_sha256, release):
    source, output = Path(source), Path(output)
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    if digest != expected_sha256.lower():
        raise ValueError("Ontology checksum mismatch")
    with source.open(encoding="utf-8") as f:
        rows = list(import_terms(f))
    if not rows:
        raise ValueError("No active disease concepts")
    with output.open("x", encoding="utf-8") as f:
        for row in rows:
            row.update(source_release=release, source_sha256=digest)
            f.write(json.dumps(row, ensure_ascii=False)+"\n")
    return len(rows)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source")
    p.add_argument("output")
    p.add_argument("--sha256", required=True)
    p.add_argument("--release", required=True)
    a = p.parse_args()
    print("Disease concepts imported:", populate(a.source,a.output,a.sha256,a.release))
