"""Research temperature scaling fitted on validation logits only."""
import torch
from torch.nn import functional as F

def fit_temperature(logits,targets,split):
    if split!="val":raise ValueError("Calibration requires validation split")
    if logits.ndim!=2 or len(logits)!=len(targets) or not len(targets) or not torch.isfinite(logits).all():raise ValueError("Invalid calibration data")
    logits=logits.detach();targets=targets.detach()
    candidates=torch.logspace(-1,1,81,device=logits.device)
    losses=torch.stack([F.cross_entropy(logits/t,targets) for t in candidates])
    return float(candidates[losses.argmin()])

def probabilities(logits,temperature):
    if not 0<temperature< float("inf"):raise ValueError("Invalid temperature")
    return torch.softmax(logits/temperature,dim=-1)
