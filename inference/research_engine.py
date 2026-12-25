"""Research-only prediction orchestration. Never infer unsupported diseases."""
import math
from inference.model_router import select_compatible

def predict(entries, request, image, runners):
    entry = select_compatible(entries, request)
    if request["task"] not in ("single_label", "multi_label"):
        raise ValueError("Classification endpoint only")
    if entry.get("evaluation_reviewed") is not True:
        raise ValueError("Checkpoint evaluation not reviewed")
    runner = runners.get(entry["architecture"])
    if runner is None:
        raise ValueError("Architecture runner unavailable")
    ids = entry["class_ids"]
    scores = list(map(float, runner(entry, image)))
    if len(scores) != len(ids) or any(not math.isfinite(s) or not 0 <= s <= 1 for s in scores):
        raise ValueError("Invalid model output")
    if request["task"] == "single_label" and not math.isclose(sum(scores), 1, abs_tol=1e-4):
        raise ValueError("Invalid categorical distribution")
    thresholds = entry.get("reviewed_thresholds", {})
    if set(thresholds) != set(ids) or any(not isinstance(t,(int,float)) or not math.isfinite(t) or not 0 < t < 1 for t in thresholds.values()):
        raise ValueError("Reviewed class thresholds required")
    findings = [{"class_id": k, "score": s, "above_threshold": s >= thresholds[k]} for k,s in zip(ids,scores)]
    return {"research_only": True, "clinical_use": False, "region": request["region"],
            "modality_id": request["modality_id"], "model_id": entry.get("model_id"),
            "findings": findings, "abstained": not any(f["above_threshold"] for f in findings),
            "limitations": ["Scores are not confirmed diagnoses", "Unmodelled diseases are not excluded"]}
