"""Attach indication candidates only to resolved disease and modality rules."""
import json
from pathlib import Path
from collections import Counter

def resolve(rules,indications):
    index={r["rule_name"].casefold():r for r in rules}
    seen=set()
    for e in indications["entries"]:
        key=(e["disease"].casefold(),e["modality"],e["role"])
        if key in seen:raise ValueError("Duplicate indication")
        seen.add(key)
        if e["role"] not in indications["roles"]:raise ValueError("Unknown role")
        r=index.get(key[0])
        if not r or e["modality"] not in r["modality_ids"]:raise ValueError("Indication without modality rule")
        yield dict(e,class_id=r["class_id"],match_status=r["match_status"],clinical_priority="not_assessed",review_status="pending",training_enabled=False)

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    for n in ("rules","indications","output"):p.add_argument(n,type=Path)
    a=p.parse_args()
    rows=list(resolve(json.loads(a.rules.read_text()),json.loads(a.indications.read_text())))
    with a.output.open("x") as f:json.dump(rows,f,indent=2)
    print("Indication audit:",dict(Counter(r["match_status"] for r in rows)))
