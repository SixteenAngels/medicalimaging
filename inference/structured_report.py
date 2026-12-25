"""Research reports preserve uncertainty and provenance."""
from datetime import datetime,timezone

def build(result,study_id):
    if result.get("research_only") is not True or not study_id:raise ValueError("Research result and study identifier required")
    return {"schema_version":1,"study_id":study_id,"generated_at":datetime.now(timezone.utc).isoformat(),"status":"requires_clinician_review","clinical_use":False,"result":result,"limitations":["Not a clinical diagnosis","Unsupported diseases cannot be excluded","Performance depends on validated population and modality"]}
