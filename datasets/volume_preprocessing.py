"""Resample regular medical volumes while preserving physical coordinates."""
import numpy as np
from scipy.ndimage import affine_transform

def resample(volume, affine, spacing, *, mask=False, max_voxels=128_000_000):
    volume=np.asarray(volume)
    affine=np.asarray(affine,dtype=float)
    spacing=np.asarray(spacing,dtype=float)
    if volume.ndim!=3 or affine.shape!=(4,4) or spacing.shape!=(3,):
        raise ValueError("Expected 3D volume, 4x4 affine and three spacings")
    if not np.isfinite(affine).all() or not np.isfinite(spacing).all() or np.any(spacing<=0):
        raise ValueError("Invalid geometry")
    old=np.linalg.norm(affine[:3,:3],axis=0)
    if np.any(old<=0) or abs(np.linalg.det(affine[:3,:3]))<1e-10:
        raise ValueError("Singular geometry")
    shape=tuple(max(1,int(np.ceil((n-1)*s/t))+1) for n,s,t in zip(volume.shape,old,spacing))
    if np.prod(shape,dtype=object)>max_voxels:
        raise ValueError("Output exceeds voxel budget")
    out_affine=affine.copy()
    out_affine[:3,:3]=affine[:3,:3]*(spacing/old)
    transform=np.linalg.solve(affine,out_affine)
    output=affine_transform(volume if mask else volume.astype(np.float32),transform[:3,:3],
        offset=transform[:3,3],output_shape=shape,order=0 if mask else 1,mode="nearest",prefilter=False)
    return output,out_affine

def normalize(volume, lower, upper):
    if not np.isfinite([lower,upper]).all() or upper<=lower:
        raise ValueError("Invalid intensity window")
    volume=np.asarray(volume,dtype=np.float32)
    if not np.isfinite(volume).all():
        raise ValueError("Nonfinite image intensity")
    return (np.clip(volume,lower,upper)-lower)/(upper-lower)
