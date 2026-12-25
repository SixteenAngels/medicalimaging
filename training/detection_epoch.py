"""Torchvision detection training primitive."""
import torch

def train_epoch(model, loader, optimizer, device):
    model.train()
    total=0.; count=0
    for images,targets in loader:
        images=[x.to(device) for x in images]
        targets=[{k:v.to(device) for k,v in t.items()} for t in targets]
        optimizer.zero_grad(set_to_none=True)
        losses=model(images,targets)
        loss=sum(losses.values())
        if not torch.isfinite(loss):raise ValueError("Nonfinite detection loss")
        loss.backward();optimizer.step()
        total+=float(loss.detach());count+=1
    if not count:raise ValueError("Empty training loader")
    return total/count
