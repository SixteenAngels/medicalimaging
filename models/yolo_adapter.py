"""Optional Ultralytics detection adapter; review dependency license before deployment."""
from pathlib import Path

def build(config, class_ids):
    from ultralytics import YOLO
    p=Path(config)
    if not p.is_file() or p.suffix not in (".yaml",".yml"):
        raise ValueError("Local architecture YAML required; no implicit checkpoint download")
    if not class_ids or len(set(class_ids))!=len(class_ids):
        raise ValueError("Unique foreground classes required")
    import yaml
    spec=yaml.safe_load(p.read_text())
    if spec.get("nc")!=len(class_ids):
        raise ValueError("Architecture class count mismatch")
    return YOLO(str(p),task="detect")
