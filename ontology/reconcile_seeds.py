"""Suggest exact-name ontology matches; never approve mappings automatically."""
import argparse
import json
import unicodedata
import re
from collections import defaultdict
from pathlib import Path

def normalize(value):
    return " ".join(unicodedata.normalize("NFKC",value).casefold().split())

def reconcile(seeds, concepts):
    index=defaultdict(set)
    related=defaultdict(set)
    for row in concepts:
        index[normalize(row["name"])].add(row["class_id"])
        for synonym in row.get("synonym_raw",[]):
            match=re.match(r'^"((?:\\.|[^"\\])*)"\s+(EXACT|BROAD|NARROW|RELATED)\b',synonym)
            if match:
                name=normalize(re.sub(r'\\(["\\])',r'\1',match.group(1)))
                (index if match.group(2)=="EXACT" else related)[name].add(row["class_id"])
    for seed in seeds:
        matches=sorted(index[normalize(seed["name"])])
        yield {**seed,"candidate_ontology_ids":matches,"nonexact_candidate_ids":sorted(related[normalize(seed["name"])]),"match_status":"unique" if len(matches)==1 else "ambiguous" if matches else "unmatched","review_status":"pending","training_enabled":False}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for name in ("seeds","registry","output"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    with a.registry.open(encoding="utf-8") as f:
        rows=list(reconcile(json.loads(a.seeds.read_text(encoding="utf-8")),(json.loads(line) for line in f if line.strip())))
    with a.output.open("x",encoding="utf-8") as f:
        json.dump(rows,f,ensure_ascii=False,indent=2)
