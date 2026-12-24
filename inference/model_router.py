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
