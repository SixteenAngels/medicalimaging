"""Flag systemic disease candidates without treating them as imaging-localizable."""
import json,re
from pathlib import Path

RULES={"multisystem":r"\b(multisystem|multi-system|multiple organ dysfunction|systemic inflammatory response)\b",
       "genetic_syndromes":r"\b(genetic syndrome|chromosomal syndrome|chromosome disorder)\b",
       "trauma":r"\b(polytrauma|multiple trauma|traumatic injury|traumatic brain injury|traumatic fracture|traumatic rupture|traumatic dislocation|traumatic amputation)\b",
       "treatment_complications":r"\b(iatrogenic|treatment-induced|postprocedural|post-procedural)\b",
       "whole_body_oncology":r"\b(cancer of unknown primary|metastatic cancer of unknown primary)\b"}

def propose(records):
    out=[]
    for row in records:
        name=row["name"]
        matches=[{"region":region,"matched_text":m.group(0),"method":"name_rule"} for region,pattern in RULES.items() if (m:=re.search(pattern,name,re.I))]
        if matches:
            out.append({"class_id":row["class_id"],"name":name,"candidate_categories":matches,
                "review_status":"pending","imaging_localization_established":False,"training_enabled":False})
    return out

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("registry",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    with a.registry.open() as f:rows=propose(json.loads(line) for line in f if line.strip())
    with a.output.open("x") as f:json.dump(rows,f,indent=2)
    print("Systemic category candidates:",len(rows))
