"""Import local OBO releases of HPO, Disease Ontology and Uberon.
Usage: python ontology/import_obo.py HP hp.obo hp.jsonl
"""
import argparse
import hashlib
import json
from pathlib import Path
from import_mondo import parse_obo

SOURCES = {"HP": "phenotype", "DOID": "disease", "UBERON": "anatomy", "MONDO": "disease"}

def records(lines, prefix):
    seen = set()
    for term in parse_obo(lines):
        identifier = term.get("id", [""])[0]
        name = term.get("name", [""])[0]
        if not identifier.startswith(prefix + ":") or not name or "true" in term.get("is_obsolete", []):
            continue
        if identifier in seen:
            raise ValueError("Duplicate ID: " + identifier)
        seen.add(identifier)
        yield {"class_id": identifier, "name": name, "source": prefix,
               "concept_type": SOURCES[prefix],
               "parents": [p.split()[0] for p in term.get("is_a", [])],
               "relationships_raw": term.get("relationship", []),
               "synonym_raw": term.get("synonym", []),
               "xref_raw": term.get("xref", []),
               "anatomical_regions": [], "modalities": [], "dataset_sources": [],
               "clinical_review": "pending", "training_enabled": False}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("prefix", choices=SOURCES)
    p.add_argument("input", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    if a.input.resolve() == a.output.resolve():
        p.error("Input and output must differ")
    raw = a.input.read_bytes()
    rows = list(records(raw.decode("utf-8").splitlines(), a.prefix))
    if not rows:
        raise ValueError("No matching active concepts")
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with a.output.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(json.dumps({"concepts": len(rows), "sha256": hashlib.sha256(raw).hexdigest()}))

if __name__ == "__main__":
    main()
