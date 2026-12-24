"""Research-only medical image loading. Preserve physical metadata separately.
Requires numpy, pydicom and nibabel. Inputs must be authorized and deidentified.
"""
import numpy as np

def load_dicom(path):
    import pydicom
    from pydicom.pixels import apply_modality_lut
    ds = pydicom.dcmread(path)
    if getattr(ds, "SamplesPerPixel", 1) != 1:
        raise ValueError("Only grayscale DICOM supported")
    pixels = np.asarray(apply_modality_lut(ds.pixel_array, ds), dtype=np.float32)
    return pixels, {"photometric": str(ds.get("PhotometricInterpretation", "")),
                    "pixel_spacing": [float(v) for v in ds.get("PixelSpacing", [])],
                    "modality": str(ds.get("Modality", ""))}

def load_nifti(path):
    import nibabel as nib
    image = nib.as_closest_canonical(nib.load(str(path)))
    if len(image.shape) != 3:
        raise ValueError("Only 3D NIfTI volumes supported")
    return image.get_fdata(dtype=np.float32), image.affine.copy()

def window(pixels, low, high, invert=False):
    if not np.isfinite([low, high]).all() or high <= low:
        raise ValueError("Invalid intensity window")
    if not np.isfinite(pixels).all():
        raise ValueError("Nonfinite pixels")
    result = np.clip((pixels - low) / (high - low), 0, 1).astype(np.float32)
    return 1 - result if invert else result
