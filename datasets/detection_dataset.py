"""Reviewed JSON detection manifests with patient-separated splits."""
import json
from pathlib import Path
import torch
from PIL import Image
from torchvision.transforms.functional import to_tensor
from torch.utils.data import Dataset

class DetectionDataset(Dataset):
    def __init__(self,manifest,root,split,class_ids, masks=False):
        self.root=Path(root).resolve();self.masks=masks;self.ids=list(class_ids)
        rows=json.loads(Path(manifest).read_text());patients={}
        for r in rows:
            if not r.get("patient_id") or r["split"] not in ("train","val","test"):raise ValueError("Invalid patient or split")
            if patients.setdefault(r["patient_id"],r["split"])!=r["split"]:raise ValueError("Patient leakage")
        self.rows=[r for r in rows if r["split"]==split]
        if not self.rows:raise ValueError("Empty split")
    def __len__(self):return len(self.rows)
    def path(self,p):
        p=(self.root/p).resolve()
        if not p.is_relative_to(self.root):raise ValueError("Unsafe path")
        return p
    def __getitem__(self,i):
        r=self.rows[i]
        with Image.open(self.path(r["image_path"])) as im:x=to_tensor(im.convert("RGB"))
        h,w=x.shape[-2:];boxes=[];labels=[];masks=[]
        for a in r["objects"]:
            b=list(map(float,a["bbox_xyxy"]))
            if len(b)!=4 or not (0<=b[0]<b[2]<=w and 0<=b[1]<b[3]<=h):raise ValueError("Invalid box")
            boxes.append(b);labels.append(self.ids.index(a["class_id"])+1)
            if self.masks:
                with Image.open(self.path(a["mask_path"])) as im:m=(to_tensor(im.convert("L"))[0]>0).to(torch.uint8)
                if tuple(m.shape)!=(h,w):raise ValueError("Mask shape mismatch")
                masks.append(m)
        t={"boxes":torch.tensor(boxes,dtype=torch.float32).reshape(-1,4),"labels":torch.tensor(labels,dtype=torch.int64)}
        if self.masks:t["masks"]=torch.stack(masks) if masks else torch.zeros((0,h,w),dtype=torch.uint8)
        return x,t

def collate(batch):return tuple(zip(*batch))
