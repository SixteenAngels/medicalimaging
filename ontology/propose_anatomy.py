"""Generate reviewable anatomy mapping proposals from reconciled disease seeds."""
import argparse
import json
from collections import defaultdict
from pathlib import Path

def propose(rows):
    mappings=defaultdict(set)
    unresolved=[]
    for row in rows:
        ids=row.get("candidate_ontology_ids",[])
        if row.get("match_status")=="unique" and len(ids)==1:
            mappings[ids[0]].add(row["region"])
        else:
            unresolved.append(row)
    return {"proposals":[{"class_id":key,"anatomical_regions":sorted(regions),
             "review_status":"pending","training_enabled":False}
             for key,regions in sorted(mappings.items())],
            "unresolved":unresolved}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("input",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    result=propose(json.loads(a.input.read_text(encoding="utf-8")))
    a.output.write_text(json.dumps(result,indent=2),encoding="utf-8")
    print("Unique concept proposals:",len(result["proposals"]))
    print("Unresolved seed rows:",len(result["unresolved"]))
