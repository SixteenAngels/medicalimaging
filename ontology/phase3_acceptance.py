"""Independent Phase 3 engineering acceptance; not clinical approval."""
import json
from pathlib import Path
from collections import Counter
from ontology.phase34_acceptance import load

def audit(root,anatomy):
    source=load(root/"registry.jsonl")
    final=load(root/"phase3-final.jsonl")
    valid={r for g in anatomy["groups"].values() for r in g}
    if not source or set(source)!=set(final):raise ValueError("Incomplete disease accounting")
    counts=Counter();regions=set();categories=set();queue=[]
    for key,r in final.items():
        direct=set(r["anatomical_regions"])
        lexical=set(r["lexical_regions"])
        phenotype=set(r["phenotype_regions"])
        combined=set(r["candidate_regions"])
        systemic={x["region"] for x in r.get("systemic_candidates",[])}
        if combined!=direct|lexical|phenotype:raise ValueError("Evidence union mismatch")
        if not (combined|systemic)<=valid:raise ValueError("Unknown anatomy")
        expected="anatomical_candidate" if combined else "systemic_candidate_only" if systemic else "insufficient_evidence"
        if r["disposition"]!=expected or r["training_enabled"]:raise ValueError("Invalid disposition or approval")
        counts[expected]+=1;regions.update(combined);categories.update(systemic)
        if not combined or r.get("unresolved_links"):
            queue.append({"class_id":key,"name":source[key]["name"],"disposition":expected,"unresolved_links":r.get("unresolved_links",[]),"review_status":"pending"})
    report={"engineering_accounting_passed":True,"concepts":len(source),"dispositions":dict(counts),"anatomical_coverage":len(regions),"category_coverage":len(regions|categories),"missing_categories":sorted(valid-regions-categories),"unresolved_review_count":len(queue),"clinical_validation_complete":False}
    (root/"phase3-acceptance.json").write_text(json.dumps(report,indent=2))
    with (root/"phase3-unresolved.jsonl").open("w") as f:
        for row in queue:f.write(json.dumps(row)+"\n")
    return report

if __name__=="__main__":
    import sys
    print("Phase 3 independent acceptance:",json.dumps(audit(Path(sys.argv[1]),json.loads(Path(sys.argv[2]).read_text()))))
