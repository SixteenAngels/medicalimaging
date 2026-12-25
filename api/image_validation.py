"""Bounded raster input inspection without persisting medical images."""
import io
from PIL import Image

MAX_BYTES=10*1024*1024
MAX_PIXELS=16000000
def inspect(data):
    if not data or len(data)>MAX_BYTES:raise ValueError("Invalid image size")
    with Image.open(io.BytesIO(data)) as im:
        if im.format not in ("PNG","JPEG"):raise ValueError("Unsupported image format")
        w,h=im.size
        if w*h>MAX_PIXELS or min(w,h)<1:raise ValueError("Invalid dimensions")
        im.verify()
        return {"format":im.format,"width":w,"height":h}
