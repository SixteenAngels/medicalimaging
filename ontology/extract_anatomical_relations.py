"""Extract explicit MONDO anatomical relations and resolve UBERON names."""
import json
from pathlib import Path
from ontology.import_mondo import parse_obo

RELATIONS={"disease_has_location","RO:0004026","RO:0001025"}
def extract(mondo,uberon):
    anatomy={}
    for term in parse_obo(uberon):
        key=term.get("id",[""])[0]
        if key.startswith("UBERON:") and "true" not in term.get("is_obsolete",[]):
            anatomy[key]=term.get("name",[""])[0]
    rows=[]
    for term in parse_obo(mondo):
        key=term.get("id",[""])[0]
        if not key.startswith("MONDO:") or "true" in term.get("is_obsolete",[]):continue
        links=set()
        for raw in term.get("relationship",[])+term.get("intersection_of",[]):
            parts=raw.split()
            if len(parts)>=2 and parts[0] in RELATIONS and parts[1].startswith("UBERON:"):
                links.add((parts[0],parts[1]))
        if links:
            rows.append({"class_id":key,"anatomy_links":[{"relation":r,"uberon_id":a,
                "name":anatomy.get(a),"resolved":a in anatomy} for r,a in sorted(links)],
                "review_status":"pending","training_enabled":False})
    return rows

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    for name in ("mondo","uberon","output"):p.add_argument(name,type=Path)
    a=p.parse_args()
    with a.mondo.open() as m,a.uberon.open() as u:rows=extract(m,u)
    with a.output.open("x") as f:json.dump(rows,f,indent=2)
    print("Diseases with explicit anatomical relations:",len(rows))
