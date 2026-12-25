"""Extract HPO phenotype anatomical candidates, preserving disease association provenance."""
import json
from pathlib import Path
from ontology.import_mondo import parse_obo
from ontology.uberon_crosswalk import crosswalk, ALIASES, norm
import re
from collections import Counter

def build(mondo,hpo,uberon,anatomy,annotations,owl_links=None):
    owl_links=owl_links or {}
    terms=list(parse_obo(uberon))
    names={t.get("id",[""])[0]:t.get("name",[""])[0] for t in terms}
    phenotypes=[]
    lexical={}
    stats=Counter()
    patterns=[(re.compile(r"\b"+re.escape(norm(k))+r"\b"),v,k) for k,v in ALIASES.items() if len(norm(k))>=4]
    for t in parse_obo(hpo):
        key=t.get("id",[""])[0]
        if not key.startswith("HP:") or "true" in t.get("is_obsolete",[]):continue
        stats["active_phenotypes"]+=1
        name=norm(t.get("name",[""])[0])
        hits=[{"region":v,"matched_phrase":k,"method":"phenotype_name_candidate"} for pattern,v,k in patterns if pattern.search(name)]
        if hits:lexical[key]={"anatomical_regions":sorted({h["region"] for h in hits}),"evidence":hits}
        links=[{"relation":rel,"uberon_id":uid,"name":names.get(uid),"resolved":uid in names} for rel,uid in sorted(owl_links.get(key,set()))]
        for raw in t.get("relationship",[])+t.get("intersection_of",[]):
            p=raw.split()
            if len(p)>=2 and p[0] in ("RO:0000052","inheres_in","RO:0001025") and p[1].startswith("UBERON:"):
                links.append({"relation":p[0],"uberon_id":p[1],"name":names.get(p[1]),"resolved":p[1] in names})
        if links:phenotypes.append({"class_id":key,"anatomy_links":links})
    mapped={r["class_id"]:r for r in crosswalk(anatomy,phenotypes,terms)}
    stats["explicit_phenotypes"]=len(mapped)
    stats["lexical_phenotypes"]=len(lexical)
    for key,row in lexical.items():
        if key not in mapped or not mapped[key]["anatomical_regions"]:mapped[key]=row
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
        if len(p)<4 or p[2].strip():continue
        stats["positive_annotation_rows"]+=1
        if p[3] not in mapped:continue
        stats["annotation_with_anatomy_candidate"]+=1
        ref=p[0].replace("Orphanet:","ORPHA:")
        ids=xrefs.get(ref,set())
        if len(ids)!=1:
            stats["unresolved_or_ambiguous_disease_xref"]+=1
            continue
        row=mapped[p[3]]
        if row["anatomical_regions"]:
            yield {"class_id":next(iter(ids)),"source_disease_id":ref,"phenotype_id":p[3],"anatomical_regions":row["anatomical_regions"],"evidence":row["evidence"],"review_status":"pending","training_enabled":False}

    print("HPO extraction diagnostics:",dict(stats))

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    for n in ("mondo","hpo","uberon","anatomy","annotations","output"):p.add_argument(n,type=Path)
    p.add_argument('--owl',type=Path)
    a=p.parse_args()
    from ontology.hpo_owl_anatomy import extract
    owl_links=extract(a.owl) if a.owl else {}
    count=0
    with a.mondo.open() as m,a.hpo.open() as h,a.uberon.open() as u,a.annotations.open() as ann,a.output.open("x") as out:
        for row in build(m,h,u,json.loads(a.anatomy.read_text()),ann,owl_links):
            out.write(json.dumps(row)+"\n");count+=1
    print("Phenotype anatomy association candidates:",count)
