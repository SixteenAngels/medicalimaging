"""Train or evaluate one volumetric segmentation epoch."""
import torch
from training.segmentation_loss import segmentation_loss

def run_epoch(model,loader,device,optimizer=None):
    model.train(optimizer is not None)
    total,count=0.,0
    with torch.set_grad_enabled(optimizer is not None):
        for images,masks in loader:
            images,masks=images.to(device),masks.to(device)
            if optimizer is not None:
                optimizer.zero_grad(set_to_none=True)
            loss=segmentation_loss(model(images),masks)
            if not torch.isfinite(loss):
                raise ValueError("Nonfinite loss")
            if optimizer is not None:
                loss.backward()
                optimizer.step()
            total+=loss.item()*images.shape[0]
            count+=images.shape[0]
    if not count:
        raise ValueError("Empty loader")
    return {"loss":total/count,"samples":count}
