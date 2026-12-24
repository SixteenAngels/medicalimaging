"""Merge JSONL ontology records by stable ID; preserve cross-references.
Cross-ontology equivalence requires review and is not inferred from names.
"""
import argparse
import json
from pathlib import Path

def merge(paths):
    registry = {}
    for path in paths:
        with path.open(encoding="utf-8") as stream:
            for line in stream:
                if not line.strip():
                    continue
                row = json.loads(line)
                key = row["class_id"]
                if key in registry and registry[key] != row:
                    raise ValueError("Conflicting records for " + key)
                row["training_enabled"] = False
                registry[key] = row
    return [registry[key] for key in sorted(registry)]

def main():
    p = argparse.ArgumentParser()
    p.add_argument("output", type=Path)
    p.add_argument("inputs", nargs="+", type=Path)
    a = p.parse_args()
    if any(a.output.resolve() == x.resolve() for x in a.inputs):
        p.error("Output must not overwrite inputs")
    rows = merge(a.inputs)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with a.output.open("w", encoding="utf-8") as out:
        for row in rows:
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("Unique concept IDs:", len(rows))

if __name__ == "__main__":
    main()
