"""Gated paired-feature training with validation checkpoint selection."""
import torch
from pathlib import Path
from torch.utils.data import DataLoader
from datasets.fusion_dataset import FusionDataset
from models.multimodal_fusion import LateFusion
from training.fusion_epoch import epoch
from training.readiness_gate import require_ready

def train(c):
    if c.get("research_only") is not True or c.get("task")!="multimodal_classification":raise ValueError("Invalid task")
    require_ready(c)
    torch.manual_seed(c.get("seed",42))
    device=c.get("device","cpu")
    model=LateFusion(c["dimensions"],c["class_ids"]).to(device)
    loaders=[DataLoader(FusionDataset(c["manifest"],c["root"],s,c["dimensions"],c["class_ids"]),batch_size=c.get("batch_size",8),shuffle=s=="train") for s in ("train","val")]
    opt=torch.optim.AdamW(model.parameters(),lr=c.get("lr",1e-4))
    out=Path(c["output"]);out.mkdir(parents=True,exist_ok=False)
    best=float("inf");history=[]
    for i in range(c.get("epochs",30)):
        a=epoch(model,loaders[0],device,opt);b=epoch(model,loaders[1],device)
        history.append({"epoch":i+1,"train_loss":a,"val_loss":b})
        if b<best:
            best=b;torch.save({"state_dict":model.state_dict(),"class_ids":c["class_ids"],"dimensions":c["dimensions"]},out/"best.pt")
    return history
