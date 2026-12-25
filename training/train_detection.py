"""Gated detection training; checkpoints remain unapproved pending evaluation."""
import torch
from pathlib import Path
from torch.utils.data import DataLoader
from datasets.detection_dataset import DetectionDataset,collate
from models.detection import build
from training.detection_epoch import train_epoch
from training.readiness_gate import require_ready

def train(c):
    if c.get("research_only") is not True or c.get("task") not in ("detection","instance_segmentation"):raise ValueError("Invalid task")
    require_ready(c)
    masks=c["task"]=="instance_segmentation"
    if c["architecture"]!=("mask_rcnn" if masks else "faster_rcnn"):raise ValueError("Architecture mismatch")
    torch.manual_seed(c.get("seed",42));device=c.get("device","cpu")
    model=build(c["architecture"],c["class_ids"]).to(device)
    ds=DetectionDataset(c["manifest"],c["root"],"train",c["class_ids"],masks)
    loader=DataLoader(ds,batch_size=c.get("batch_size",2),shuffle=True,collate_fn=collate)
    opt=torch.optim.AdamW(model.parameters(),lr=c.get("lr",1e-4))
    out=Path(c["output"]);out.mkdir(parents=True,exist_ok=False)
    history=[]
    for i in range(c.get("epochs",30)):
        history.append(train_epoch(model,loader,opt,device))
    torch.save({"state_dict":model.state_dict(),"class_ids":c["class_ids"],"architecture":c["architecture"],"evaluation_reviewed":False},out/"last.pt")
    return history
