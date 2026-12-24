"""Small 3D CNN for research classification of preprocessed volumes."""
from torch import nn

class VolumeClassifier(nn.Module):
    def __init__(self, class_ids, channels=1):
        super().__init__()
        self.class_ids = tuple(class_ids)
        if len(self.class_ids) < 2 or len(set(self.class_ids)) != len(self.class_ids) or channels < 1:
            raise ValueError("Invalid classes or channels")
        blocks = []
        for width in (32, 64, 128):
            blocks.extend([nn.Conv3d(channels, width, 3, padding=1, bias=False),
                           nn.GroupNorm(8, width), nn.ReLU(), nn.MaxPool3d(2)])
            channels = width
        self.features = nn.Sequential(*blocks, nn.AdaptiveAvgPool3d(1))
        self.head = nn.Linear(channels, len(self.class_ids))

    def forward(self, x):
        if x.ndim != 5 or min(x.shape[2:]) < 8:
            raise ValueError("Expected N,C,D,H,W with spatial dimensions >= 8")
        return self.head(self.features(x).flatten(1))
