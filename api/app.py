"""Research API status and architecture inventory; no unvalidated inference."""
from fastapi import FastAPI
app=FastAPI(title="Medical Imaging Research Platform",version="0.1.0")
@app.get("/health")
def health():
    return {"status":"ok","research_only":True,"clinical_use":False}
@app.get("/v1/capabilities")
def capabilities():
    return {"tasks":["single_label","multi_label","segmentation","detection","instance_segmentation","multimodal_classification"],"inference_available":False,"reason":"Reviewed model deployment required"}

from fastapi import Depends, Request, HTTPException
from api.security import authorize
from api.image_validation import inspect, MAX_BYTES
from api.audit import record
from PIL import Image

@app.post("/v1/images/inspect", dependencies=[Depends(authorize)])
async def inspect_image(request: Request):
    if request.headers.get("content-type","").split(";")[0] not in ("image/png","image/jpeg"):
        raise HTTPException(415,"PNG or JPEG required")
    data=bytearray()
    async for chunk in request.stream():
        if len(data)+len(chunk)>MAX_BYTES:
            record("image_inspection","too_large")
            raise HTTPException(413,"Image too large")
        data.extend(chunk)
    try:
        result=inspect(data)
    except (ValueError,OSError,Image.DecompressionBombError):
        record("image_inspection","rejected")
        raise HTTPException(422,"Invalid image")
    record("image_inspection","accepted")
    return {"research_only":True,**result}
