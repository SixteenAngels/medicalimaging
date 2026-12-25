"""Research detection models with explicit foreground classes."""
from torchvision.models.detection import maskrcnn_resnet50_fpn, fasterrcnn_resnet50_fpn

def build(architecture, class_ids):
    ids=list(class_ids)
    if not ids or len(set(ids))!=len(ids):
        raise ValueError("Unique foreground classes required")
    factories={"mask_rcnn":maskrcnn_resnet50_fpn,"faster_rcnn":fasterrcnn_resnet50_fpn}
    if architecture not in factories:
        raise ValueError("Unsupported detection architecture")
    return factories[architecture](weights=None,weights_backbone=None,num_classes=len(ids)+1)
