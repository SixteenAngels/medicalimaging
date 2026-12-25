"""Inspect labelled benchmark arrays without pickle or patient identity assumptions."""
import numpy as np
import hashlib
import json
from pathlib import Path
def inspect(path,classes):
    seen={};report={}
    with np.load(path,allow_pickle=False) as data:
        for split in ("train","val","test"):
            x,y=data[split+"_images"],data[split+"_labels"]
            if len(x)!=len(y) or not len(x):raise ValueError("Invalid sample count")
            if y.ndim!=2 or y.shape[1] not in (1,classes):raise ValueError("Invalid label shape")
            if not np.issubdtype(y.dtype,np.integer) or np.any(y<0) or np.any(y>=(classes if y.shape[1]==1 else 2)):raise ValueError("Invalid labels")
            duplicates=0
            for image in x:
                key=hashlib.sha256(image.tobytes()).hexdigest()
                if key in seen and seen[key]!=split:duplicates+=1
                seen.setdefault(key,split)
            report[split]={"samples":len(x),"image_shape":list(x.shape[1:]),"cross_split_exact_duplicates":duplicates,"label_counts":np.bincount(y[:,0],minlength=classes).tolist() if y.shape[1]==1 else y.sum(axis=0).tolist()}
    return {"splits":report,"patient_split_verified":False,"training_enabled":False}
if __name__=="__main__":
    import sys
    print(json.dumps(inspect(Path(sys.argv[1]),int(sys.argv[2])),indent=2))
