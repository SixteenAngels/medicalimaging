"""Apply explicitly reviewed disease-to-anatomy mappings.
Mapping JSON: {"MONDO:123": ["brain"]}. No automatic training approval.
"""
import argparse
import json
from pathlib import Path

def apply(rows, mapping, anatomy):
    allowed = {region for regions in anatomy["groups"].values() for region in regions}
    unknown = set(mapping) - {row["class_id"] for row in rows}
    if unknown:
        raise ValueError("Unknown concept IDs: " + ", ".join(sorted(unknown)))
    for row in rows:
        regions = mapping.get(row["class_id"], row.get("anatomical_regions", []))
        if not isinstance(regions, list) or any(not isinstance(r, str) or r not in allowed for r in regions):
            raise ValueError("Invalid anatomical mapping for " + row["class_id"])
        yield {**row, "anatomical_regions": sorted(set(regions)), "training_enabled": False}

def main():
    p = argparse.ArgumentParser()
    for name in ("registry", "mapping", "anatomy", "output"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    if a.output.resolve() in {a.registry.resolve(), a.mapping.resolve(), a.anatomy.resolve()}:
        p.error("Output must differ from inputs")
    rows = [json.loads(line) for line in a.registry.read_text(encoding="utf-8").splitlines() if line.strip()]
    result = list(apply(rows, json.loads(a.mapping.read_text()), json.loads(a.anatomy.read_text())))
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in result), encoding="utf-8")
    print("Mapped concepts:", sum(bool(row["anatomical_regions"]) for row in result))

if __name__ == "__main__":
    main()
