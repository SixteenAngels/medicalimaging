"""Configuration-driven research segmentation training."""
import argparse
import json
from pathlib import Path
import torch
from torch.utils.data import DataLoader
from datasets.segmentation_dataset import SegmentationDataset
from models.unet3d import UNet3D
from training.fit_segmentation import fit

def train(config):
    ids=config["class_ids"]
    if len(ids)<2 or len(set(ids))!=len(ids):
        raise ValueError("Unique background and foreground class IDs required")
    if config.get("research_only") is not True:
        raise ValueError("Research-only acknowledgement required")
    torch.manual_seed(config.get("seed",42))
    datasets=[SegmentationDataset(config["manifest"],config["root"],split,len(ids),
        augment=config.get("allow_spatial_flips",False) and split=="train") for split in ("train","val")]
    loaders=[DataLoader(ds,batch_size=config.get("batch_size",1),shuffle=i==0) for i,ds in enumerate(datasets)]
    model=UNet3D(1,len(ids),widths=tuple(config.get("widths",[16,32,64,128])),attention=config.get("attention",False))
    return fit(model,*loaders,config["output"],ids,device=config.get("device","cpu"),
        epochs=config.get("epochs",30),patience=config.get("patience",5),lr=config.get("lr",1e-4))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("config",type=Path)
    a=p.parse_args()
    train(json.loads(a.config.read_text()))
