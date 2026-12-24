"""Reusable training/evaluation epoch for dynamic classifiers."""
import torch
from torch import nn

def run_epoch(model, loader, device, task, optimizer=None):
    if task not in ("single_label", "multi_label"):
        raise ValueError("Unsupported task")
    training = optimizer is not None
    model.train(training)
    total_loss, observations = 0.0, 0
    with torch.set_grad_enabled(training):
        for images, targets in loader:
            images, targets = images.to(device), targets.to(device)
            if training:
                optimizer.zero_grad(set_to_none=True)
            logits = model(images)
            if task == "single_label":
                loss = nn.functional.cross_entropy(logits, targets.long())
                count = targets.numel()
            else:
                if logits.shape != targets.shape:
                    raise ValueError("Multilabel shape mismatch")
                mask = ~torch.isnan(targets)
                count = int(mask.sum().item())
                if not count:
                    continue
                known = targets[mask]
                if not torch.all((known == 0) | (known == 1)):
                    raise ValueError("Invalid binary target")
                loss = nn.functional.binary_cross_entropy_with_logits(logits[mask], known.float())
            if not torch.isfinite(loss):
                raise ValueError("Nonfinite loss")
            if training:
                loss.backward()
                optimizer.step()
            total_loss += loss.detach().item() * count
            observations += count
    if not observations:
        raise ValueError("No usable targets")
    return {"loss": total_loss / observations, "observations": observations}
