"""Export benchmark volumes without inventing physical spacing or patient identity."""
import csv,json
from pathlib import Path
import numpy as np
def export(source,root,labels):
    if not labels or len(set(labels))!=len(labels):raise ValueError("Invalid labels")
    root.mkdir(parents=True,exist_ok=False)
    with np.load(source,allow_pickle=False) as d,(root/"volume_manifest.csv").open("x",newline="") as f:
        writer=csv.writer(f);writer.writerow(["image_path","split","benchmark_index","class_index","source_label","patient_id","spacing_mm","orientation"])
        for s in ("train","val","test"):
            x,y=d[s+"_images"],d[s+"_labels"]
            if x.ndim!=4 or y.shape!=(len(x),1) or not np.issubdtype(y.dtype,np.integer):raise ValueError("Invalid volume or labels")
            for i,(volume,target) in enumerate(zip(x,y)):
                k=int(target[0])
                if not 0<=k<len(labels) or not np.isfinite(volume).all():raise ValueError("Invalid sample")
                p=Path(s)/f"class_{k:03d}"/f"{i:08d}.npy"
                (root/p).parent.mkdir(parents=True,exist_ok=True)
                np.save(root/p,volume,allow_pickle=False)
                writer.writerow([p.as_posix(),s,i,k,labels[k],"","",""])
    (root/"readiness.json").write_text(json.dumps({"training_enabled":False,"patient_split_verified":False,"physical_geometry_verified":False,"labels":labels}))
if __name__=="__main__":
    import sys
    export(Path(sys.argv[1]),Path(sys.argv[2]),json.loads(sys.argv[3]))
