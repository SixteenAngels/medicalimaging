"""Paired feature manifests for late fusion, with patient separation."""
import json
from pathlib import Path
import numpy as np
import torch
from torch.utils.data import Dataset

class FusionDataset(Dataset):
    def __init__(self,manifest,root,split,dimensions,class_ids):
        self.root=Path(root).resolve();self.dimensions=dimensions;self.ids=list(class_ids)
        rows=json.loads(Path(manifest).read_text());patients={};encounters=set()
        for r in rows:
            if not r.get("patient_id") or not r.get("encounter_id") or r["split"] not in ("train","val","test"):raise ValueError("Missing pairing metadata")
            if patients.setdefault(r["patient_id"],r["split"])!=r["split"]:raise ValueError("Patient leakage")
            key=(r["patient_id"],r["encounter_id"])
            if key in encounters:raise ValueError("Duplicate encounter")
            encounters.add(key)
            if set(r["features"])!=set(dimensions):raise ValueError("Missing modality")
        self.rows=[r for r in rows if r["split"]==split]
        if not self.rows:raise ValueError("Empty split")
    def __len__(self):return len(self.rows)
    def __getitem__(self,i):
        r=self.rows[i];features={}
        for k,d in self.dimensions.items():
            p=(self.root/r["features"][k]).resolve()
            if not p.is_relative_to(self.root):raise ValueError("Unsafe path")
            a=np.load(p,allow_pickle=False)
            if a.shape!=(d,) or not np.isfinite(a).all():raise ValueError("Invalid feature vector")
            features[k]=torch.tensor(a,dtype=torch.float32)
        return features,self.ids.index(r["class_id"])
