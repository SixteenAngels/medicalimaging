"""Configuration-driven research segmentation training."""
import argparse
import json
from pathlib import Path
import torch
from torch.utils.data import DataLoader
from datasets.segmentation_dataset import SegmentationDataset
from models.unet3d import UNet3D
from training.fit_segmentation import fit
from training.readiness_gate import require_ready

def train(config):
    if config.get("task") != "segmentation":
        raise ValueError("Segmentation task required")
    require_ready(config)
    ids=config["class_ids"]
    if len(ids)<2 or len(set(ids))!=len(ids):
        raise ValueError("Unique background and foreground class IDs required")
    if config.get("research_only") is not True:
        raise ValueError("Research-only acknowledgement required")
    torch.manual_seed(config.get("seed",42))
    datasets=[SegmentationDataset(config["manifest"],config["root"],split,len(ids),
        augment=config.get("allow_spatial_flips",False) and split=="train") for split in ("train","val")]
    loaders=[DataLoader(ds,batch_size=config.get("batch_size",1),shuffle=i==0) for i,ds in enumerate(datasets)]
    architecture=config.get("architecture","unet3d")
    if architecture=="transformer_unet3d":
        from models.transformer_unet3d import TransformerUNet3D
        model=TransformerUNet3D(1,len(ids),width=config.get("width",32),heads=config.get("heads",4),
            layers=config.get("layers",2),max_tokens=config.get("max_tokens",512))
    elif architecture=="unetr":
        from models.unetr import build
        model=build(ids,image_size=tuple(config["image_size"]),in_channels=1)
    elif architecture=="unet3d":
        model=UNet3D(1,len(ids),widths=tuple(config.get("widths",[16,32,64,128])),attention=config.get("attention",False))
    else:
        raise ValueError("Unknown segmentation architecture")
    return fit(model,*loaders,config["output"],ids,device=config.get("device","cpu"),
        epochs=config.get("epochs",30),patience=config.get("patience",5),lr=config.get("lr",1e-4))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("config",type=Path)
    a=p.parse_args()
    train(json.loads(a.config.read_text()))
