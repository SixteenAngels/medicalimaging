"""Account for every disease and anatomical region without asserting dataset absence."""
import json,re
from collections import defaultdict,Counter
from pathlib import Path
from ontology.phase34_acceptance import load
from datasets.audit_coverage import audit
def norm(s):return re.sub(r"[^a-z0-9]+"," ",s.casefold()).strip()
def build(source,anatomy,modalities,regions,registry):
    if not source or set(source)!=set(anatomy) or set(source)!=set(modalities):raise ValueError("Incomplete ontology")
    coverage=audit(regions,registry)
    names=defaultdict(set)
    for key,r in source.items():
        names[norm(r["name"])].add(key)
        for raw in r.get("synonym_raw",[]):
            m=re.match(r'"([^"]+)" EXACT\b',raw)
            if m:names[norm(m[1])].add(key)
    links=defaultdict(list);unresolved=[]
    for d in registry:
        if d.get("training_enabled"):raise ValueError("Unexpected training approval")
        for label in d.get("labels",[]):
            ids=sorted(names[norm(label)]) if norm(label) not in ("normal","any","unknown","other","background","healthy") else []
            row={"dataset_id":d["dataset_id"],"source_label":label,"candidate_ids":ids,"review_status":"pending","training_enabled":False}
            if len(ids)==1:links[ids[0]].append(row)
            else:unresolved.append(row)
    rows=[]
    for key,r in source.items():
        candidates=links[key]
        mapped=bool(modalities[key]["modality_candidates"])
        rows.append({"class_id":key,"name":r["name"],"candidate_regions":anatomy[key]["candidate_regions"],"imaging_status":"candidate_not_validated" if mapped else "insufficient_evidence","dataset_status":"lexical_candidate_pending_review" if candidates else "no_candidate_identified_in_current_registry","dataset_candidates":candidates,"training_enabled":False})
    report={"engineering_accounting_passed":len(rows)==len(source),"concepts":len(rows),"dataset_status":dict(Counter(r["dataset_status"] for r in rows)),"imaging_status":dict(Counter(r["imaging_status"] for r in rows)),"dataset_count":len(registry),"region_count":sum(len(v) for v in regions["groups"].values()),"candidate_region_count":coverage["candidate_region_count"],"regions_without_candidates":coverage["regions_without_candidates"],"unresolved_labels":len(unresolved),"clinical_verification_complete":False,"discovery_exhaustive":False}
    return rows,unresolved,report
def main(root):
    rows,unresolved,report=build(load(root/"registry.jsonl"),load(root/"phase3-final.jsonl"),load(root/"phase4-modalities.jsonl"),json.loads(Path("ontology/anatomy.json").read_text()),json.loads(Path("datasets/registry/candidates.json").read_text()))
    with (root/"phase5-disease-ledger.jsonl").open("w") as f:
        for r in rows:f.write(json.dumps(r)+"\n")
    (root/"phase5-unresolved-labels.json").write_text(json.dumps(unresolved,indent=2))
    (root/"phase5-acceptance.json").write_text(json.dumps(report,indent=2))
    print("Phase 5 accounting:",json.dumps(report))
if __name__=="__main__":
    import sys
    main(Path(sys.argv[1]))
