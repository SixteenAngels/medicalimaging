"""Overlapping patch inference for large NCDHW volumes."""
import itertools
import torch
import torch.nn.functional as F

@torch.inference_mode()
def predict(model,volume,patch_size=(64,64,64),overlap=.5):
    if volume.ndim!=5 or volume.shape[0]!=1 or len(patch_size)!=3 or min(patch_size)<1 or not 0<=overlap<1:
        raise ValueError("Invalid volume or patch configuration")
    original=volume.shape[2:]
    pad=[max(0,p-n) for p,n in zip(patch_size,original)]
    volume=F.pad(volume,(0,pad[2],0,pad[1],0,pad[0]))
    shape=volume.shape[2:]
    starts=[]
    for n,p in zip(shape,patch_size):
        s=list(range(0,n-p+1,max(1,int(p*(1-overlap)))))
        if s[-1]!=n-p:s.append(n-p)
        starts.append(s)
    counts=torch.zeros((1,1,*shape),device=volume.device)
    result=None
    was_training=model.training
    model.eval()
    try:
        for z,y,x in itertools.product(*starts):
            sl=(slice(None),slice(None),slice(z,z+patch_size[0]),slice(y,y+patch_size[1]),slice(x,x+patch_size[2]))
            logits=model(volume[sl]).float()
            if logits.shape[2:]!=tuple(patch_size):
                raise ValueError("Model output must match patch geometry")
            if result is None:
                result=torch.zeros((1,logits.shape[1],*shape),device=logits.device)
            result[sl]+=logits
            counts[sl]+=1
        return (result/counts)[:,:,:original[0],:original[1],:original[2]]
    finally:
        model.train(was_training)
