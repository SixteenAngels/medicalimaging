"""Physical-space surface distances for fully annotated binary 3D masks."""
import numpy as np
from scipy.ndimage import binary_erosion, distance_transform_edt, generate_binary_structure

def evaluate(prediction,target,spacing,tolerance_mm=1.0):
    p,t=np.asarray(prediction),np.asarray(target)
    spacing=np.asarray(spacing,dtype=float)
    if p.ndim!=3 or p.shape!=t.shape or spacing.shape!=(3,) or not np.isfinite(spacing).all() or np.any(spacing<=0):
        raise ValueError("Invalid mask geometry")
    if not np.isfinite(tolerance_mm) or tolerance_mm<0:
        raise ValueError("Invalid tolerance")
    if not np.isin(p,[0,1]).all() or not np.isin(t,[0,1]).all():
        raise ValueError("Fully annotated binary masks required")
    p,t=p.astype(bool),t.astype(bool)
    if not p.any() or not t.any():
        return {"hd95_mm":None,"surface_dice":None,"status":"both_empty" if not p.any() and not t.any() else "one_empty"}
    structure=generate_binary_structure(3,1)
    ps=p & ~binary_erosion(p,structure=structure,border_value=0)
    ts=t & ~binary_erosion(t,structure=structure,border_value=0)
    a=distance_transform_edt(~ts,sampling=spacing)[ps]
    b=distance_transform_edt(~ps,sampling=spacing)[ts]
    return {"hd95_mm":float(max(np.percentile(a,95),np.percentile(b,95))),
            "surface_dice":float(((a<=tolerance_mm).sum()+(b<=tolerance_mm).sum())/(len(a)+len(b))),
            "status":"ok","surface_weighting":"voxel_count"}
