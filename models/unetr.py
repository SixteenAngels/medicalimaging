"""Optional MONAI UNETR adapter for 3D research segmentation."""
def build(class_ids, image_size=(96,96,96), in_channels=1):
    from monai.networks.nets import UNETR
    if len(class_ids)<2 or len(set(class_ids))!=len(class_ids):
        raise ValueError("Unique classes including background required")
    if len(image_size)!=3 or any(x<16 or x%16 for x in image_size):
        raise ValueError("Spatial dimensions must be multiples of 16")
    return UNETR(in_channels=in_channels,out_channels=len(class_ids),img_size=tuple(image_size),feature_size=16,hidden_size=768,mlp_dim=3072,num_heads=12,spatial_dims=3)
