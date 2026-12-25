"""Combine reviewed predictions only for identical tasks and class sets."""
import math

def combine(predictions, weights):
    if not predictions or len(predictions)!=len(weights):
        raise ValueError("Prediction and weight count mismatch")
    if any(not math.isfinite(w) or w<=0 for w in weights):
        raise ValueError("Invalid weights")
    first=predictions[0]
    ids=first["class_ids"]
    if not ids or len(set(ids))!=len(ids):raise ValueError("Invalid classes")
    for p in predictions:
        if p.get("evaluation_reviewed") is not True or any(p.get(k)!=first.get(k) for k in ("class_ids","task","region","modality_id","sample_id")):
            raise ValueError("Incompatible or unreviewed predictions")
        if not p.get("sample_id") or len(p["scores"])!=len(ids) or any(not math.isfinite(s) or not 0<=s<=1 for s in p["scores"]):
            raise ValueError("Invalid scores or sample identity")
        if p["task"]=="single_label" and not math.isclose(sum(p["scores"]),1,abs_tol=1e-4):
            raise ValueError("Invalid categorical probabilities")
    total=sum(weights)
    return {"class_ids":ids,"scores":[sum(w*p["scores"][i] for w,p in zip(weights,predictions))/total for i in range(len(ids))],"research_only":True}
