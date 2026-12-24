"""Multiclass segmentation objective with ignored voxels and soft Dice."""
import torch
import torch.nn.functional as F

def segmentation_loss(logits,target,ignore_index=-100,gamma=2.0,dice_weight=1.0):
    if logits.ndim!=5 or target.shape!=logits.shape[:1]+logits.shape[2:]:
        raise ValueError("Expected NCDHW logits and NDHW integer targets")
    valid=target!=ignore_index
    if not valid.any():
        raise ValueError("No annotated voxels")
    ce=F.cross_entropy(logits,target,ignore_index=ignore_index,reduction="none")[valid]
    focal=((1-torch.exp(-ce))**gamma*ce).mean()
    safe=target.masked_fill(~valid,0)
    truth=F.one_hot(safe,num_classes=logits.shape[1]).movedim(-1,1).float()
    mask=valid.unsqueeze(1)
    probs=logits.softmax(1)*mask
    truth=truth*mask
    axes=(0,2,3,4)
    support=truth.sum(axes)
    dice=(2*(probs*truth).sum(axes)+1e-6)/(probs.sum(axes)+support+1e-6)
    return focal+dice_weight*(1-dice[support>0].mean())
