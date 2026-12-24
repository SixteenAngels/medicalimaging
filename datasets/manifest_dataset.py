"""Manifest-backed 2D and 3D research datasets."""
import csv
import json
from pathlib import Path
import torch
from torch.utils.data import Dataset
from PIL import Image
import numpy as np

class ManifestDataset(Dataset):
    def __init__(self, manifest, root, split, class_ids, task, transform=None, volume=False):
        self.root = Path(root).resolve()
        self.ids = list(class_ids)
        if len(self.ids) < 2 or len(set(self.ids)) != len(self.ids):
            raise ValueError("Invalid class IDs")
        if task not in ("single_label", "multi_label") or split not in ("train", "val", "test"):
            raise ValueError("Invalid task or split")
        self.task, self.transform, self.volume = task, transform, volume
        with open(manifest, encoding="utf-8-sig", newline="") as f:
            self.rows = [r for r in csv.DictReader(f) if r["split"] == split]
        if not self.rows:
            raise ValueError("Empty split")

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, i):
        row = self.rows[i]
        path = (self.root / row["image_path"]).resolve()
        if self.root not in path.parents:
            raise ValueError("Path outside root")
        if self.volume:
            array = np.load(path, allow_pickle=False)
            if array.ndim != 3 or not np.isfinite(array).all():
                raise ValueError("Expected finite preprocessed 3D array")
            image = torch.from_numpy(array.astype(np.float32))[None]
        else:
            with Image.open(path) as src:
                image = src.convert("RGB")
            if self.transform is None:
                raise ValueError("2D transform required")
        if self.transform:
            image = self.transform(image)
        if self.task == "single_label":
            target = torch.tensor(self.ids.index(row["label"]), dtype=torch.long)
        else:
            labels = json.loads(row["labels_json"])
            if not isinstance(labels, dict) or set(labels) - set(self.ids):
                raise ValueError("Unknown labels")
            if any(v is not None and (type(v) is not int or v not in (0, 1)) for v in labels.values()):
                raise ValueError("Invalid annotation")
            target = torch.tensor([float("nan") if labels.get(c) is None else labels[c] for c in self.ids], dtype=torch.float32)
        return image, target
