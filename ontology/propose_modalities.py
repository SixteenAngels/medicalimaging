"""Suggest imaging modalities by anatomical region, not diagnostic capability."""
import argparse
import json
from pathlib import Path

MODALITIES={
"neurology":["MRI","CT"],
"head_neck":["MRI","CT","ultrasound"],
"respiratory":["X-ray","CT"],
"cardiovascular":["ultrasound","MRI","CT","angiography"],
"digestive":["ultrasound","CT","MRI","endoscopy"],
"urinary_endocrine":["ultrasound","CT","MRI"],
"reproductive":["ultrasound","MRI"],
"musculoskeletal":["X-ray","MRI","CT","ultrasound"],
"immune":["histopathology","microscopy","ultrasound","CT"],
"systemic":["CT","MRI","PET","histopathology"]
}
OVERRIDES={
"retina":["fundus photography","OCT","fluorescein angiography"],
"cornea_lens":["slit lamp photography","anterior segment OCT"],
"skin":["clinical photography","dermoscopy","histopathology"],
"hair_nails":["clinical photography","dermoscopy","microscopy"],
"blood_cells":["microscopy"],
"bone_marrow":["microscopy","histopathology","MRI"],
"breast":["mammography","ultrasound","MRI","histopathology"],
"oral_dental":["X-ray","cone beam CT"],
"fetal_anatomy":["ultrasound","MRI"],
"thyroid":["ultrasound","scintigraphy","histopathology"]
}
def propose(anatomy,mappings):
    index={region:OVERRIDES.get(region,MODALITIES[group]) for group,regions in anatomy["groups"].items() for region in regions}
    for row in mappings["proposals"]:
        yield {"class_id":row["class_id"],"region_modalities":{r:index[r] for r in row["anatomical_regions"]},
               "basis":"anatomical region only","review_status":"pending","training_enabled":False}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for name in ("anatomy","mappings","output"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    rows=list(propose(json.loads(a.anatomy.read_text()),json.loads(a.mappings.read_text())))
    a.output.write_text(json.dumps(rows,indent=2))
    print("Modality proposals:",len(rows))
