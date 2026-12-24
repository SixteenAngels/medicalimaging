"""Per-class overlap metrics for aligned segmentation masks."""
import numpy as np

def evaluate(prediction,target,num_classes,ignore_index=-100):
    p,t=np.asarray(prediction),np.asarray(target)
    if p.shape!=t.shape:
        raise ValueError("Mask shapes differ")
    valid=t!=ignore_index
    if np.any((t[valid]<0)|(t[valid]>=num_classes)) or np.any((p[valid]<0)|(p[valid]>=num_classes)):
        raise ValueError("Invalid class index")
    results=[]
    for c in range(num_classes):
        a,b=(p==c)&valid,(t==c)&valid
        intersection=int((a&b).sum())
        na,nb=int(a.sum()),int(b.sum())
        union=na+nb-intersection
        results.append({"class_index":c,"dice":2*intersection/(na+nb) if na+nb else None,
                        "iou":intersection/union if union else None,"target_voxels":nb,"predicted_voxels":na})
    return results
