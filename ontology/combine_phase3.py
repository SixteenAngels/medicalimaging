"""Combine candidate evidence without conflating phenotype with disease location."""
import json
from pathlib import Path
from collections import defaultdict,Counter

def combine(base,lexical,phenotypes):
    lex=defaultdict(list);phen=defaultdict(list)
    for r in lexical:lex[r["class_id"]].append(r)
    for r in phenotypes:phen[r["class_id"]].append(r)
    seen=set();counts=Counter();regions=Counter()
    for r in base:
        key=r["class_id"]
        if key in seen:raise ValueError("Duplicate concept")
        seen.add(key)
        direct=set(r["anatomical_regions"])
        l={a for x in lex[key] for a in x["anatomical_regions"]}
        p={a for x in phen[key] for a in x["anatomical_regions"]}
        union=direct|l|p
        counts.update(["total"])
        if direct:counts.update(["ontology_or_seed"])
        if l:counts.update(["lexical"])
        if p:counts.update(["phenotype"])
        if union:counts.update(["any_anatomical_candidate"])
        else:counts.update(["no_anatomical_candidate"])
        regions.update(union)
        yield dict(r,lexical_regions=sorted(l),phenotype_regions=sorted(p),
            candidate_regions=sorted(union),lexical_evidence=lex[key],phenotype_evidence=phen[key],
            review_reasons=sorted((set(r.get("review_reasons",[]))-{"missing_anatomical_evidence"})|({"missing_anatomical_evidence"} if not union else set())),
            clinical_review="pending",training_enabled=False)
    if (set(lex)|set(phen))-seen:raise ValueError("Evidence for unknown concepts")
    print("Combined evidence audit:",json.dumps(dict(counts)))
    print("Candidate region counts:",json.dumps(dict(sorted(regions.items()))))

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    for n in ("base","lexical","phenotypes","output"):p.add_argument(n,type=Path)
    a=p.parse_args()
    with a.base.open() as b,a.phenotypes.open() as h,a.output.open("x") as out:
        for row in combine((json.loads(l) for l in b if l.strip()),json.loads(a.lexical.read_text()),(json.loads(l) for l in h if l.strip())):
            out.write(json.dumps(row)+"\n")
