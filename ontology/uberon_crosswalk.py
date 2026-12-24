"""Conservative exact-name UBERON crosswalk with explicit unresolved links."""
import json,re
from pathlib import Path

def norm(s):
    return re.sub(r"[^a-z0-9]+"," ",s.lower()).strip()

ALIASES={
"lung":"lungs","brain":"brain","cerebellum":"cerebellum","brainstem":"brainstem",
"pituitary gland":"pituitary","meninx":"meninges","spinal cord":"spinal_cord",
"retina":"retina","optic nerve":"optic_nerve","cornea":"cornea_lens","lens of camera-type eye":"cornea_lens",
"thyroid gland":"thyroid","parathyroid gland":"parathyroid","trachea":"trachea_bronchi",
"bronchus":"trachea_bronchi","pleura":"pleura","heart":"heart_myocardium","myocardium":"heart_myocardium",
"heart valve":"heart_valves","coronary artery":"coronary_arteries","aorta":"aorta","vein":"veins",
"esophagus":"esophagus","stomach":"stomach","small intestine":"small_intestine","duodenum":"duodenum",
"colon":"colon","rectum":"rectum_anus","anus":"rectum_anus","vermiform appendix":"appendix",
"liver":"liver","gall bladder":"gallbladder","bile duct":"bile_ducts","pancreas":"pancreas",
"peritoneum":"peritoneum_mesentery","mesentery":"peritoneum_mesentery","kidney":"kidneys",
"ureter":"ureters","urinary bladder":"bladder","urethra":"urethra","adrenal gland":"adrenal",
"mammary gland":"breast","prostate gland":"prostate","testis":"testes_scrotum","scrotum":"testes_scrotum",
"ovary":"ovaries","uterine cervix":"cervix","uterus":"uterus","uterine tube":"fallopian_tubes",
"femur":"thigh_femur","tibia":"tibia_fibula","fibula":"tibia_fibula","skeletal muscle tissue":"skeletal_muscles",
"tendon":"tendons_ligaments","ligament":"tendons_ligaments","skin of body":"skin","bone marrow":"bone_marrow",
"lymph node":"lymph_nodes","spleen":"spleen","thymus":"thymus"}

def crosswalk(anatomy,rows):
    regions={r for group in anatomy["groups"].values() for r in group}
    names={norm(r):r for r in regions}
    names.update({norm(k):v for k,v in ALIASES.items()})
    if not set(names.values())<=regions:raise ValueError("Unknown region")
    out=[]
    for row in rows:
        mapped=[];unresolved=[]
        for link in row["anatomy_links"]:
            region=names.get(norm(link.get("name") or ""))
            if region and link.get("resolved"):
                mapped.append(dict(link,region=region))
            else:unresolved.append(link)
        out.append({"class_id":row["class_id"],"anatomical_regions":sorted({m["region"] for m in mapped}),
            "evidence":mapped,"unresolved_links":unresolved,"review_status":"pending","training_enabled":False})
    return out

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    for name in ("anatomy","links","output"):p.add_argument(name,type=Path)
    a=p.parse_args()
    rows=crosswalk(json.loads(a.anatomy.read_text()),json.loads(a.links.read_text()))
    with a.output.open("x") as f:json.dump(rows,f,indent=2)
    print("Direct crosswalk mapped concepts:",sum(bool(r["anatomical_regions"]) for r in rows))
