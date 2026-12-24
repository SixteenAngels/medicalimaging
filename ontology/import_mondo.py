"""Import active disease concepts from a local MONDO OBO release.
Run: python ontology/import_mondo.py mondo.obo output.jsonl
No imported concept is automatically eligible for imaging training.
"""
import argparse
import json
import hashlib
from pathlib import Path

def parse_obo(lines):
    term = None
    for raw in lines:
        line = raw.strip()
        if line.startswith("[") and line.endswith("]"):
            if term is not None:
                yield term
            term = {} if line == "[Term]" else None
        elif term is not None and ": " in line:
            key, value = line.split(": ", 1)
            term.setdefault(key, []).append(value)
    if term is not None:
        yield term

def import_terms(lines):
    seen = set()
    for term in parse_obo(lines):
        identifier = term.get("id", [""])[0]
        name = term.get("name", [""])[0]
        if not identifier.startswith("MONDO:") or not name or "true" in term.get("is_obsolete", []):
            continue
        if identifier in seen:
            raise ValueError("Duplicate ontology ID: " + identifier)
        seen.add(identifier)
        yield {
            "class_id": identifier,
            "name": name,
            "source": "MONDO",
            "parents": [p.split()[0] for p in term.get("is_a", [])],
            "synonym_raw": term.get("synonym", []),
            "xref_raw": term.get("xref", []),
            "anatomical_regions": [],
            "modalities": [],
            "dataset_sources": [],
            "clinical_review": "pending",
            "training_enabled": False,
        }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.input.resolve() == args.output.resolve():
        parser.error("Input and output must differ")
    raw = args.input.read_bytes()
    records = list(import_terms(raw.decode("utf-8").splitlines()))
    if not records:
        raise ValueError("No active MONDO concepts found")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as out:
        for record in records:
            out.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(json.dumps({"concepts": len(records), "source_sha256": hashlib.sha256(raw).hexdigest()}))

if __name__ == "__main__":
    main()
