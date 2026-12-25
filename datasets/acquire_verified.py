"""Acquire reviewed artifacts without enabling training or bypassing access controls."""
import json
from pathlib import Path
from datasets.download import download
def acquire(registry,plan,root):
    index={r["dataset_id"]:r for r in registry}
    seen=set()
    for item in plan:
        key=item["dataset_id"]
        if key in seen or key not in index:raise ValueError("Unknown or duplicate dataset")
        seen.add(key)
        row=index[key]
        if row.get("license_reviewed") is not True or item.get("download_authorized") is not True or not item.get("authorization_reference"):raise ValueError("Acquisition authorization missing")
        filename=item["filename"]
        if Path(filename).name!=filename or filename in (".","..") or Path(key).name!=key or key in (".",".."):raise ValueError("Unsafe path")
        if item["url"]!=row.get("verified_artifact_url"):raise ValueError("Artifact URL not reviewed")
        output=root/key/filename
        download(item["url"],output,item["sha256"],item["max_bytes"])
        yield {"dataset_id":key,"artifact":str(output),"sha256":item["sha256"],"training_enabled":False}
if __name__=="__main__":
    import sys
    a,b,c=map(Path,sys.argv[1:])
    for row in acquire(json.loads(a.read_text()),json.loads(b.read_text()),c):print(json.dumps(row))
