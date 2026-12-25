"""Configurable 2D research classifiers; no weights downloaded by default."""
from torch import nn
from torchvision import models

def build(architecture, class_ids, pretrained=False):
    ids = list(class_ids)
    if len(ids) < 2 or len(set(ids)) != len(ids):
        raise ValueError("At least two unique classes required")
    specs = {
        "resnet18": (models.resnet18, models.ResNet18_Weights, "fc"),
        "resnet50": (models.resnet50, models.ResNet50_Weights, "fc"),
        "densenet121": (models.densenet121, models.DenseNet121_Weights, "classifier"),
        "efficientnet_b0": (models.efficientnet_b0, models.EfficientNet_B0_Weights, "efficient"),
        "swin_t": (models.swin_t, models.Swin_T_Weights, "head"),
        "swin_s": (models.swin_s, models.Swin_S_Weights, "head"),
        "vit_b_16": (models.vit_b_16, models.ViT_B_16_Weights, "vit"),
    }
    if architecture not in specs:
        raise ValueError("Unsupported architecture")
    factory, weights, head = specs[architecture]
    model = factory(weights=weights.DEFAULT if pretrained else None)
    if head == "efficient":
        model.classifier[-1] = nn.Linear(model.classifier[-1].in_features, len(ids))
    elif head == "vit":
        model.heads.head = nn.Linear(model.heads.head.in_features, len(ids))
    else:
        setattr(model, head, nn.Linear(getattr(model, head).in_features, len(ids)))
    return model
