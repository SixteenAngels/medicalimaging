"""Conservative lexical anatomical suggestions, separate from ontology evidence."""
import re,json
from pathlib import Path
from ontology.uberon_crosswalk import ALIASES,norm

def propose(records):
    aliases={norm(k):v for k,v in ALIASES.items() if len(norm(k))>=4}
    patterns=[(re.compile(r"\b"+re.escape(k)+r"\b"),v,k) for k,v in sorted(aliases.items())]
    for row in records:
        name=norm(row["name"])
        hits=[{"region":v,"matched_phrase":k} for pattern,v,k in patterns if pattern.search(name)]
        if hits:
            yield {"class_id":row["class_id"],"name":row["name"],"anatomical_regions":sorted({h["region"] for h in hits}),"evidence":hits,"method":"lexical_candidate","review_status":"pending","training_enabled":False}

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("registry",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    with a.registry.open() as f:rows=list(propose(json.loads(l) for l in f if l.strip()))
    with a.output.open("x") as f:json.dump(rows,f,indent=2)
    print("Lexical anatomy candidates:",len(rows))
