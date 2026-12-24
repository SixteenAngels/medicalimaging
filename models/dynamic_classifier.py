"""Dynamic ResNet18 heads and masked multilabel loss for research."""
import torch
from torch import nn
from torchvision.models import resnet18, ResNet18_Weights

def build_model(class_ids, pretrained=False):
    if len(class_ids) < 2 or len(set(class_ids)) != len(class_ids):
        raise ValueError("At least two unique class IDs required")
    model = resnet18(weights=ResNet18_Weights.DEFAULT if pretrained else None)
    model.fc = nn.Linear(model.fc.in_features, len(class_ids))
    return model

def masked_multilabel_loss(logits, targets):
    if logits.shape != targets.shape:
        raise ValueError("Shape mismatch")
    known = ~torch.isnan(targets)
    if not known.any():
        raise ValueError("Batch has no known labels")
    selected = targets[known]
    if not torch.all((selected == 0) | (selected == 1)):
        raise ValueError("Targets must be binary or NaN")
    return nn.functional.binary_cross_entropy_with_logits(logits[known], selected)

def checkpoint(model, class_ids, task):
    if task not in ("single_label", "multi_label"):
        raise ValueError("Unsupported task")
    if len(class_ids) != model.fc.out_features or len(set(class_ids)) != len(class_ids):
        raise ValueError("Class mapping mismatch")
    return {"state_dict": model.state_dict(), "class_ids": list(class_ids),
            "architecture": "resnet18", "task": task}
