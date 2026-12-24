"""Reconstruct a regular single-frame DICOM series with physical geometry."""
import numpy as np

def reconstruct(slices):
    from pydicom.pixels import apply_modality_lut
    if len(slices)<2:
        raise ValueError("At least two slices required")
    first=slices[0]
    orientation=np.asarray(first.ImageOrientationPatient,dtype=float)
    row,col=orientation[:3],orientation[3:]
    normal=np.cross(row,col)
    if not np.isclose(np.linalg.norm(normal),1,atol=1e-4):
        raise ValueError("Invalid orientation")
    spacing=np.asarray(first.PixelSpacing,dtype=float)
    if np.any(spacing<=0):
        raise ValueError("Invalid pixel spacing")
    entries=[]
    for ds in slices:
        if ds.SeriesInstanceUID!=first.SeriesInstanceUID or ds.FrameOfReferenceUID!=first.FrameOfReferenceUID:
            raise ValueError("Mixed series or reference frames")
        if not np.allclose(ds.ImageOrientationPatient,orientation,atol=1e-4) or not np.allclose(ds.PixelSpacing,spacing):
            raise ValueError("Inconsistent geometry")
        pos=np.asarray(ds.ImagePositionPatient,dtype=float)
        pixels=np.asarray(apply_modality_lut(ds.pixel_array,ds),dtype=np.float32)
        if pixels.ndim!=2 or pixels.shape!=(first.Rows,first.Columns):
            raise ValueError("Unsupported frame shape")
        entries.append((float(pos@normal),pos,pixels))
    entries.sort(key=lambda x:x[0])
    gaps=np.diff([e[0] for e in entries])
    step=float(np.median(gaps))
    if step<=0 or not np.allclose(gaps,step,rtol=.01,atol=.01):
        raise ValueError("Duplicate slices or irregular spacing")
    origin=entries[0][1]
    for i,(_,pos,_) in enumerate(entries):
        if not np.allclose(pos,origin+i*step*normal,atol=.1,rtol=0):
            raise ValueError("Tilted or shifted slices require resampling")
    affine=np.eye(4)
    affine[:3,0]=normal*step
    affine[:3,1]=col*spacing[0]
    affine[:3,2]=row*spacing[1]
    affine[:3,3]=origin
    return np.stack([e[2] for e in entries]),affine
