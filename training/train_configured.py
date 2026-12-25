"""Run a configured 2D or preprocessed 3D research training job."""
import argparse
import json
import torch
from torch.utils.data import DataLoader
from torchvision import transforms
from datasets.manifest_dataset import ManifestDataset
from models.backbones import build
from models.volume_classifier import VolumeClassifier
from training.fit import fit
from training.readiness_gate import require_ready

def main():
    p = argparse.ArgumentParser()
    p.add_argument("config")
    a = p.parse_args()
    with open(a.config, encoding="utf-8") as f:
        c = json.load(f)
    require_ready(c)
    ids, task, architecture = c["class_ids"], c["task"], c["architecture"]
    volume = architecture == "volume_cnn"
    torch.manual_seed(c.get("seed", 42))
    size = c.get("image_size", 224)
    if architecture == "vit_b_16" and size != 224:
        raise ValueError("ViT requires 224 pixel input")
    transform = None if volume else transforms.Compose([transforms.Resize((size,size)), transforms.ToTensor(),
        transforms.Normalize([.485,.456,.406],[.229,.224,.225])])
    model = VolumeClassifier(ids) if volume else build(architecture, ids, c.get("pretrained", False))
    loaders = {}
    for split in ("train","val"):
        ds = ManifestDataset(c["manifest"],c["root"],split,ids,task,transform,volume)
        loaders[split] = DataLoader(ds,batch_size=c.get("batch_size",8),shuffle=split=="train")
    fit(model,loaders["train"],loaders["val"],ids,task,c["output"],
        device=c.get("device","cpu"),epochs=c.get("epochs",30),patience=c.get("patience",5),
        lr=c.get("lr",1e-4),architecture=architecture)

if __name__ == "__main__":
    main()
