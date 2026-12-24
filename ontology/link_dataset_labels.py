"""Join reviewed dataset annotations to stable ontology concepts."""
import json
import argparse
from pathlib import Path

def link(registry, datasets, mappings):
    concepts = {r["class_id"]:r for r in registry}
    sources = {r["dataset_id"]:r for r in datasets}
    seen = set()
    for m in mappings:
        dataset, label, concept = m["dataset_id"], m["label"], m["class_id"]
        if dataset not in sources or label not in sources[dataset]["labels"] or concept not in concepts:
            raise ValueError("Unknown dataset, label or concept")
        if m.get("relation") not in ("exact","broader","narrower","related"):
            raise ValueError("Explicit semantic relation required")
        key = (dataset,label,concept)
        if key in seen:
            raise ValueError("Duplicate mapping")
        seen.add(key)
        yield {**m,"training_eligible": bool(m.get("reviewed") is True and m["relation"]=="exact"
                    and sources[dataset].get("training_enabled") is True
                    and concepts[concept].get("training_enabled") is True)}

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    for name in ("registry","datasets","mappings","output"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    registry=[json.loads(s) for s in a.registry.read_text(encoding="utf-8").splitlines() if s.strip()]
    rows=list(link(registry,json.loads(a.datasets.read_text()),json.loads(a.mappings.read_text())))
    with a.output.open("x",encoding="utf-8") as f:
        json.dump(rows,f,indent=2)
