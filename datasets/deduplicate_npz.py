"""Quarantine all exact pixel duplicates spanning splits, without inventing patient IDs."""
import hashlib,json
from pathlib import Path
import numpy as np
def clean(source,destination):
    if destination.exists():raise FileExistsError(destination)
    splits=("train","val","test")
    groups={};arrays={}
    with np.load(source,allow_pickle=False) as data:
        for s in splits:
            x,y=data[s+"_images"],data[s+"_labels"]
            if len(x)!=len(y):raise ValueError("Mismatched annotations")
            arrays[s]=(x,y)
            for i,img in enumerate(x):
                h=hashlib.sha256(str(img.shape).encode()+str(img.dtype).encode()+img.tobytes()).hexdigest()
                groups.setdefault(h,[]).append((s,i))
    quarantine={s:set() for s in splits}
    for members in groups.values():
        if len({s for s,i in members})>1:
            for s,i in members:quarantine[s].add(i)
    out={};report={}
    for s,(x,y) in arrays.items():
        keep=np.array([i not in quarantine[s] for i in range(len(x))],dtype=bool)
        if not keep.any():raise ValueError("Empty cleaned split")
        out[s+"_images"],out[s+"_labels"]=x[keep],y[keep]
        report[s]={"original":len(x),"retained":int(keep.sum()),"quarantined":sorted(quarantine[s])}
    with destination.open("xb") as f:np.savez_compressed(f,**out)
    return {"splits":report,"patient_split_verified":False,"training_enabled":False}
if __name__=="__main__":
    import sys
    print(json.dumps(clean(Path(sys.argv[1]),Path(sys.argv[2])),indent=2))
