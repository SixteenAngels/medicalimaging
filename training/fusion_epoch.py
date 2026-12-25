"""Train or evaluate aligned multimodal feature batches."""
import torch
from torch.nn import functional as F

def epoch(model, loader, device, optimizer=None):
    model.train(optimizer is not None)
    total=0.;count=0
    with torch.set_grad_enabled(optimizer is not None):
        for features,labels in loader:
            features={k:v.to(device) for k,v in features.items()}
            labels=labels.to(device)
            if optimizer is not None:optimizer.zero_grad(set_to_none=True)
            logits=model(features)
            loss=F.cross_entropy(logits,labels)
            if not torch.isfinite(loss):raise ValueError("Nonfinite fusion loss")
            if optimizer is not None:loss.backward();optimizer.step()
            total+=float(loss.detach())*len(labels);count+=len(labels)
    if not count:raise ValueError("Empty loader")
    return total/count
