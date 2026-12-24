"""Load paired, pre-aligned 3D image and integer mask arrays."""
import csv
from pathlib import Path
import numpy as np
import torch
from torch.utils.data import Dataset

class SegmentationDataset(Dataset):
    def __init__(self,manifest,root,split,num_classes,augment=False,ignore_index=-100):
        self.root=Path(root).resolve()
        self.num_classes=num_classes
        self.ignore_index=ignore_index
        self.augment=augment and split=="train"
        with open(manifest,newline="") as f:
            rows=list(csv.DictReader(f))
        patients={}
        for r in rows:
            if not r["patient_id"] or r["split"] not in ("train","val","test"):
                raise ValueError("Invalid patient or split")
            if patients.setdefault(r["patient_id"],r["split"])!=r["split"]:
                raise ValueError("Patient leakage")
        self.rows=[r for r in rows if r["split"]==split]
        if not self.rows:
            raise ValueError("Empty split")
    def __len__(self):
        return len(self.rows)
    def load(self,name):
        p=(self.root/name).resolve()
        if not p.is_relative_to(self.root) or p.suffix!=".npy":
            raise ValueError("Unsafe array path")
        return np.load(p,allow_pickle=False)
    def __getitem__(self,i):
        r=self.rows[i]
        x,y=self.load(r["image_path"]),self.load(r["mask_path"])
        if x.ndim!=3 or x.shape!=y.shape or not np.isfinite(x).all() or not np.issubdtype(y.dtype,np.integer):
            raise ValueError("Invalid paired volume")
        if np.any((y!=self.ignore_index)&((y<0)|(y>=self.num_classes))):
            raise ValueError("Invalid mask label")
        if self.augment:
            for axis in range(3):
                if torch.rand(()).item()<.5:
                    x,y=np.flip(x,axis),np.flip(y,axis)
        return torch.from_numpy(x.astype(np.float32).copy())[None],torch.from_numpy(y.astype(np.int64).copy())
