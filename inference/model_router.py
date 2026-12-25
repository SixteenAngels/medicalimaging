"""Research-only model routing using explicit anatomical region and modality."""
def select(entries,region,modality,task):
    if task not in ("single_label","multi_label","segmentation"):
        raise ValueError("Unsupported task")
    matches=[]
    for entry in entries:
        if entry.get("research_enabled") is not True:
            continue
        if entry.get("region")!=region or entry.get("modality")!=modality or entry.get("task")!=task:
            continue
        if not entry.get("checkpoint") or not entry.get("class_ids"):
            raise ValueError("Incomplete model registration")
        matches.append(entry)
    if len(matches)!=1:
        raise ValueError("No unique eligible research model for requested input")
    return matches[0]

def select_compatible(entries,request):
    """Route only explicitly enabled research models with matching metadata."""
    from ontology.modality_compatibility import compatible
    required=("region","modality_id","representation","task","class_ids")
    if any(not request.get(k) for k in required):raise ValueError("Incomplete request")
    matches=[]
    for entry in entries:
        if entry.get("research_enabled") is not True or entry.get("region")!=request["region"]:continue
        if not compatible(request,entry)["metadata_compatible"]:continue
        if not entry.get("checkpoint") or not entry.get("architecture"):raise ValueError("Incomplete model registration")
        matches.append(entry)
    if len(matches)!=1:raise ValueError("No unique compatible research model")
    return matches[0]
