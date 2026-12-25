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

ALIASES.update({
"ankle":"ankle","ankle joint":"ankle","forearm":"forearm","radius bone":"forearm","ulna":"forearm",
"upper arm":"upper_arm","humerus":"upper_arm","shoulder":"shoulder_clavicle","clavicle":"shoulder_clavicle",
"scapula":"shoulder_clavicle","shoulder joint":"shoulder_clavicle","thoracic vertebra":"thoracic_spine",
"thoracic vertebral column":"thoracic_spine","sacrum":"sacrum_coccyx","coccyx":"sacrum_coccyx",
"femoral artery":"peripheral_arteries","popliteal artery":"peripheral_arteries","brachial artery":"peripheral_arteries",
"radial artery":"peripheral_arteries","ulnar artery":"peripheral_arteries","iliac artery":"peripheral_arteries",
"cervical vertebra":"cervical_spine","lumbar vertebra":"lumbar_spine","hip joint":"pelvis_hip",
"knee joint":"knee","elbow joint":"elbow","wrist joint":"wrist_hand","hand":"wrist_hand","foot":"foot_toes",
"nasal cavity":"nose_sinuses","paranasal sinus":"nose_sinuses","oral cavity":"oral_dental",
"tooth":"oral_dental","pharynx":"pharynx_larynx","larynx":"pharynx_larynx",
"middle ear":"external_middle_ear","external ear":"external_middle_ear","inner ear":"inner_ear_temporal_bone",
"salivary gland":"salivary_glands","peripheral nerve":"peripheral_nerves","cranial nerve":"cranial_nerves",
"pulmonary artery":"pulmonary_vessels","pulmonary vein":"pulmonary_vessels","hair":"hair_nails","nail":"hair_nails"
})

def crosswalk(anatomy,rows,uberon_terms=()):
    from collections import deque
    nodes={}
    for term in uberon_terms:
        key=term.get("id",[""])[0]
        if key.startswith("UBERON:") and "true" not in term.get("is_obsolete",[]):
            nodes[key]=term

    regions={r for group in anatomy["groups"].values() for r in group}
    names={norm(r):r for r in regions}
    names.update({norm(k):v for k,v in ALIASES.items()})
    if not set(names.values())<=regions:raise ValueError("Unknown region")
    def resolve(key):
        queue=deque([(key,0)])
        seen=set()
        matches=set()
        depth=None
        while queue:
            current,d=queue.popleft()
            if current in seen or (depth is not None and d>depth):continue
            seen.add(current)
            term=nodes.get(current,{})
            region=names.get(norm(term.get("name",[""])[0]))
            if region:
                matches.add(region);depth=d
            else:
                queue.extend((p.split()[0],d+1) for p in term.get("is_a",[]))
        return sorted(matches)
    out=[]
    for row in rows:
        mapped=[];unresolved=[]
        for link in row["anatomy_links"]:
            region=names.get(norm(link.get("name") or ""))
            if region and link.get("resolved"):
                mapped.append(dict(link,region=region))
            else:
                candidates=resolve(link["uberon_id"]) if link.get("resolved") else []
                if candidates:
                    mapped.extend(dict(link,region=r,method="uberon_ancestor_candidate") for r in candidates)
                else:unresolved.append(link)
        out.append({"class_id":row["class_id"],"anatomical_regions":sorted({m["region"] for m in mapped}),
            "evidence":mapped,"unresolved_links":unresolved,"review_status":"pending","training_enabled":False})
    return out

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    for name in ("anatomy","links","output"):p.add_argument(name,type=Path)
    p.add_argument("--uberon",type=Path)
    a=p.parse_args()
    from ontology.import_mondo import parse_obo
    terms=[]
    if a.uberon:
        with a.uberon.open() as f:terms=list(parse_obo(f))
    rows=crosswalk(json.loads(a.anatomy.read_text()),json.loads(a.links.read_text()),terms)
    with a.output.open("x") as f:json.dump(rows,f,indent=2)
    print("Direct crosswalk mapped concepts:",sum(bool(r["anatomical_regions"]) for r in rows))
