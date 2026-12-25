"""Research API status and architecture inventory; no unvalidated inference."""
from fastapi import FastAPI
app=FastAPI(title="Medical Imaging Research Platform",version="0.1.0")
@app.get("/health")
def health():
    return {"status":"ok","research_only":True,"clinical_use":False}
@app.get("/v1/capabilities")
def capabilities():
    return {"tasks":["single_label","multi_label","segmentation","detection","instance_segmentation","multimodal_classification"],"inference_available":False,"reason":"Reviewed model deployment required"}
