"""Convert explicitly mapped patient-labelled CSV annotations into a training manifest."""
import argparse
import csv
import json
from pathlib import Path

def adapt(source, mapping, output, image_column, patient_column, label_column):
    if not mapping or any(not isinstance(v,str) or not v.strip() for v in mapping.values()):
        raise ValueError("Explicit nonempty class ID mapping required")
    rows=[]
    with Path(source).open(newline="",encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        if not {image_column,patient_column,label_column}.issubset(reader.fieldnames or []):
            raise ValueError("Required annotation columns missing")
        for row in reader:
            image,patient,label=(row[k].strip() for k in (image_column,patient_column,label_column))
            if not image or not patient or label not in mapping:
                raise ValueError("Missing image, patient identifier or mapped label")
            path=Path(image)
            if path.is_absolute() or ".." in path.parts or "\\" in image:
                raise ValueError("Unsafe image path")
            rows.append({"image_path":image,"patient_id":patient,"label":mapping[label]})
    if not rows:
        raise ValueError("No labelled samples")
    with Path(output).open("x",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=["image_path","patient_id","label"])
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for name in ("source","mapping","output"):
        p.add_argument(name,type=Path)
    for name in ("image","patient","label"):
        p.add_argument("--"+name+"-column",required=True)
    a=p.parse_args()
    print("Adapted rows:",adapt(a.source,json.loads(a.mapping.read_text()),a.output,a.image_column,a.patient_column,a.label_column))
