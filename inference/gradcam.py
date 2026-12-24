"""Grad-CAM for convolutional models, research visualization only."""
import torch
from torch.nn import functional as F

def gradcam(model, layer, image, class_index):
    if image.ndim != 4 or image.shape[0] != 1:
        raise ValueError("Expected one NCHW image")
    captured = []
    handle = layer.register_forward_hook(lambda module, args, output: captured.append(output))
    previous = model.training
    try:
        model.eval()
        with torch.enable_grad():
            logits = model(image.detach().requires_grad_(True))
            if not 0 <= class_index < logits.shape[1] or len(captured) != 1:
                raise ValueError("Invalid class or target layer")
            activation = captured[0]
            if activation.ndim != 4:
                raise ValueError("Target layer must produce NCHW activations")
            gradient = torch.autograd.grad(logits[0, class_index], activation)[0]
            cam = (gradient.mean((2, 3), keepdim=True) * activation).sum(1, keepdim=True).relu()
            cam = F.interpolate(cam, size=image.shape[-2:], mode="bilinear", align_corners=False)
            cam = cam - cam.amin()
            return (cam / cam.amax().clamp_min(1e-8)).detach()
    finally:
        handle.remove()
        model.train(previous)
