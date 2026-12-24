"""Produce an exhaustive review queue; never equate missing evidence with no anatomy."""
import json
from pathlib import Path
from collections import Counter

def build(rows,systemic):
    index={r["class_id"]:r for r in systemic}
    seen=set()
    for row in rows:
        key=row["class_id"]
        if key in seen:raise ValueError("Duplicate concept")
        seen.add(key)
        categories=index.get(key,{}).get("candidate_categories",[])
        reasons=["clinical_review_required"]
        if not row["anatomical_regions"]:reasons.append("missing_anatomical_evidence")
        if row.get("unresolved_links"):reasons.append("unresolved_uberon_links")
        if categories:reasons.append("systemic_category_review")
        yield dict(row,systemic_candidates=categories,review_reasons=reasons,training_enabled=False)
    if set(index)-seen:raise ValueError("Unknown systemic concept")

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    for name in ("merged","systemic","output"):p.add_argument(name,type=Path)
    a=p.parse_args()
    counts=Counter()
    with a.merged.open() as source,a.output.open("x") as out:
        for row in build((json.loads(l) for l in source if l.strip()),json.loads(a.systemic.read_text())):
            counts.update(row["review_reasons"])
            out.write(json.dumps(row)+"\n")
    print("Phase 3 review queue:",dict(counts))
