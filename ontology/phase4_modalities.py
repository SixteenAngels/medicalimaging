"""Build disease-specific modality review candidates from separated phase 3 evidence."""
import json
from pathlib import Path
from collections import Counter
from ontology.propose_modalities import MODALITIES,OVERRIDES

def build(anatomy,rows):
    index={r:OVERRIDES.get(r,MODALITIES[g]) for g,rs in anatomy["groups"].items() for r in rs}
    counts=Counter()
    for row in rows:
        evidence={}
        for field,kind in (("anatomical_regions","ontology_or_seed"),("lexical_regions","lexical"),("phenotype_regions","phenotype")):
            for region in row.get(field,[]):
                if region not in index:raise ValueError("Unknown region")
                for modality in index[region]:
                    evidence.setdefault((region,modality),set()).add(kind)
        proposals=[{"region":r,"modality":m,"evidence_types":sorted(k),"purpose":"anatomical_imaging_candidate","diagnostic_capability":"not_established","review_status":"pending"} for (r,m),k in sorted(evidence.items())]
        counts["concepts"]+=1
        counts["with_candidates" if proposals else "without_candidates"]+=1
        counts["region_modality_pairs"]+=len(proposals)
        yield {"class_id":row["class_id"],"modality_candidates":proposals,"imaging_eligibility":"not_assessed","training_enabled":False}
    print("Phase 4 modality audit:",json.dumps(dict(counts)))

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    for n in ("anatomy","registry","output"):p.add_argument(n,type=Path)
    a=p.parse_args()
    with a.registry.open() as f,a.output.open("x") as out:
        for row in build(json.loads(a.anatomy.read_text()),(json.loads(l) for l in f if l.strip())):out.write(json.dumps(row)+"\n")
