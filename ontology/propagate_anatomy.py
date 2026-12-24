"""Propagate candidate anatomy through disease hierarchy without approving mappings."""
from collections import defaultdict, deque

def propagate(records,proposals):
    ids={r["class_id"] for r in records}
    children=defaultdict(set)
    for r in records:
        for parent in r.get("parents",[]):
            if parent in ids:
                children[parent].add(r["class_id"])
    evidence=defaultdict(lambda:defaultdict(set))
    for p in proposals:
        origin=p["class_id"]
        if origin not in ids:
            raise ValueError("Unknown mapping concept")
        for region in p["anatomical_regions"]:
            queue=deque([origin])
            seen=set()
            while queue:
                key=queue.popleft()
                if key in seen:continue
                seen.add(key)
                evidence[key][region].add(origin)
                queue.extend(sorted(children[key]))
    return [{"class_id":key,"anatomical_regions":sorted(evidence[key]),
             "evidence":[{"region":region,"seed_ids":sorted(origins),
                          "method":"direct_seed" if key in origins else "ancestor_candidate"}
                         for region,origins in sorted(evidence[key].items())],
             "review_status":"pending" if evidence[key] else "unmapped",
             "training_enabled":False} for key in sorted(ids)]

if __name__=="__main__":
    import argparse,json
    from pathlib import Path
    p=argparse.ArgumentParser()
    p.add_argument("registry",type=Path)
    p.add_argument("proposals",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    records=[json.loads(line) for line in a.registry.read_text().splitlines() if line.strip()]
    proposals=json.loads(a.proposals.read_text())["proposals"]
    rows=propagate(records,proposals)
    with a.output.open("x") as f:
        for row in rows:f.write(json.dumps(row)+"\n")
    print("Concepts:",len(rows),"with candidate anatomy:",sum(bool(r["anatomical_regions"]) for r in rows))
