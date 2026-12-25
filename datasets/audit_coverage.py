"""Report candidate dataset coverage without treating unverified labels as trainable."""
import argparse
import json
from collections import defaultdict,Counter
from pathlib import Path

def audit(anatomy, datasets):
    regions={r for group in anatomy["groups"].values() for r in group}
    coverage=defaultdict(list)
    disease=defaultdict(list)
    reviewed=defaultdict(list)
    unknown=[]
    seen=set()
    for row in datasets:
        key=row["dataset_id"]
        if key in seen:
            raise ValueError("Duplicate dataset ID: "+key)
        seen.add(key)
        assigned=row.get("anatomical_regions",row.get("region",row.get("anatomy",[])))
        if isinstance(assigned,str):
            assigned=[assigned]
        if not isinstance(assigned,list):
            raise ValueError("Invalid region assignment")
        if not assigned:
            unknown.append({"dataset_id":key,"region":None})
        for region in assigned:
            if region not in regions:
                unknown.append({"dataset_id":key,"region":region})
            else:
                coverage[region].append(key)
                labels=[str(x).strip().lower() for x in row.get('labels',[])]
                if row.get('disease_labelled') is not False and any(x not in ('','normal','healthy','abnormal','background','unknown','other') for x in labels) and row.get('task')!='anatomical_segmentation':
                    disease[region].append(key)
                    if all(row.get(k) is True for k in ('annotations_verified','license_reviewed','patient_split_verified','clinical_reviewed')):
                        reviewed[region].append(key)
    return {"dataset_count":len(datasets),"candidate_region_count":len(coverage),
            "candidate_coverage":dict(sorted(coverage.items())),
            "disease_candidate_region_count":len(disease),
            "disease_candidate_coverage":dict(sorted(disease.items())),
            "regions_without_disease_candidates":sorted(regions-disease.keys()),
            "reviewed_disease_region_count":len(reviewed),
            "reviewed_disease_coverage":dict(sorted(reviewed.items())),
            "regions_without_candidates":sorted(regions-coverage.keys()),
            "unresolved_region_assignments":unknown,
            "task_counts":dict(Counter(r.get("task","unknown") for r in datasets)),
            "enabled_dataset_count":sum(r.get("training_enabled") is True for r in datasets)}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for name in ("anatomy","datasets","output"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    result=audit(json.loads(a.anatomy.read_text()),json.loads(a.datasets.read_text()))
    a.output.write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
