"""Late feature fusion for explicitly paired modalities."""
import torch
from torch import nn

class LateFusion(nn.Module):
    def __init__(self, dimensions, class_ids, hidden=128):
        super().__init__()
        if len(dimensions)<2 or any(d<=0 for d in dimensions.values()):
            raise ValueError("Two or more valid modality dimensions required")
        if len(class_ids)<2 or len(set(class_ids))!=len(class_ids):
            raise ValueError("Unique classes required")
        self.names=tuple(sorted(dimensions))
        self.projections=nn.ModuleDict({k:nn.Sequential(nn.Linear(dimensions[k],hidden),nn.LayerNorm(hidden),nn.GELU()) for k in self.names})
        self.head=nn.Linear(hidden*len(self.names),len(class_ids))
    def forward(self, features):
        if set(features)!=set(self.names):
            raise ValueError("Missing or unexpected modalities")
        if any(x.ndim!=2 for x in features.values()) or len({x.shape[0] for x in features.values()})!=1:
            raise ValueError("Expected aligned feature batches")
        return self.head(torch.cat([self.projections[k](features[k]) for k in self.names],dim=1))
