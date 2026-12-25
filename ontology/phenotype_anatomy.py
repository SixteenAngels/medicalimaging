"""Extract HPO phenotype anatomical candidates, preserving disease association provenance."""
import json
from pathlib import Path
from ontology.import_mondo import parse_obo
from ontology.uberon_crosswalk import crosswalk

def build(mondo,hpo,uberon,anatomy,annotations):
    terms=list(parse_obo(uberon))
    names={t.get("id",[""])[0]:t.get("name",[""])[0] for t in terms}
    phenotypes=[]
    for t in parse_obo(hpo):
        key=t.get("id",[""])[0]
        if not key.startswith("HP:") or "true" in t.get("is_obsolete",[]):continue
        links=[]
        for raw in t.get("relationship",[])+t.get("intersection_of",[]):
            p=raw.split()
            if len(p)>=2 and p[0] in ("RO:0000052","inheres_in","RO:0001025") and p[1].startswith("UBERON:"):
                links.append({"relation":p[0],"uberon_id":p[1],"name":names.get(p[1]),"resolved":p[1] in names})
        if links:phenotypes.append({"class_id":key,"anatomy_links":links})
    mapped={r["class_id"]:r for r in crosswalk(anatomy,phenotypes,terms)}
    xrefs={}
    for t in parse_obo(mondo):
        key=t.get("id",[""])[0]
        if not key.startswith("MONDO:") or "true" in t.get("is_obsolete",[]):continue
        for x in t.get("xref",[]):
            ref=x.split()[0].replace("Orphanet:","ORPHA:")
            xrefs.setdefault(ref,set()).add(key)
    for line in annotations:
        if line.startswith("#"):continue
        p=line.rstrip("\n").split("\t")
        if len(p)<4 or p[2].strip() or p[3] not in mapped:continue
        ref=p[0].replace("Orphanet:","ORPHA:")
        ids=xrefs.get(ref,set())
        if len(ids)!=1:continue
        row=mapped[p[3]]
        if row["anatomical_regions"]:
            yield {"class_id":next(iter(ids)),"source_disease_id":ref,"phenotype_id":p[3],"anatomical_regions":row["anatomical_regions"],"evidence":row["evidence"],"review_status":"pending","training_enabled":False}

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    for n in ("mondo","hpo","uberon","anatomy","annotations","output"):p.add_argument(n,type=Path)
    a=p.parse_args()
    count=0
    with a.mondo.open() as m,a.hpo.open() as h,a.uberon.open() as u,a.annotations.open() as ann,a.output.open("x") as out:
        for row in build(m,h,u,json.loads(a.anatomy.read_text()),ann):
            out.write(json.dumps(row)+"\n");count+=1
    print("Phenotype anatomy association candidates:",count)
