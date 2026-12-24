"""3D U-Net with a global transformer bottleneck for bounded research patches."""
import torch
from torch import nn
import torch.nn.functional as F
from models.unet3d import block

class TransformerUNet3D(nn.Module):
    def __init__(self,in_channels,num_classes,width=32,heads=4,layers=2,max_tokens=512):
        super().__init__()
        if width<1 or heads<1 or (width*4)%heads or layers<1 or max_tokens<1 or num_classes<1:
            raise ValueError("Invalid transformer configuration")
        self.max_tokens=max_tokens
        self.enc1=block(in_channels,width)
        self.enc2=block(width,width*2)
        self.bottom=block(width*2,width*4)
        self.position=nn.Conv3d(width*4,width*4,3,padding=1,groups=width*4)
        self.transformer=nn.TransformerEncoder(nn.TransformerEncoderLayer(width*4,heads,
            dim_feedforward=width*8,batch_first=True,norm_first=True),layers)
        self.dec2=block(width*6,width*2)
        self.dec1=block(width*3,width)
        self.head=nn.Conv3d(width,num_classes,1)
    def forward(self,x):
        a=self.enc1(x)
        b=self.enc2(F.max_pool3d(a,2))
        z=self.bottom(F.max_pool3d(b,2))
        shape=z.shape
        if shape[2]*shape[3]*shape[4]>self.max_tokens:
            raise ValueError("Patch exceeds transformer token budget")
        z=z+self.position(z)
        z=self.transformer(z.flatten(2).transpose(1,2)).transpose(1,2).reshape(shape)
        z=self.dec2(torch.cat((F.interpolate(z,size=b.shape[2:],mode="trilinear",align_corners=False),b),1))
        z=self.dec1(torch.cat((F.interpolate(z,size=a.shape[2:],mode="trilinear",align_corners=False),a),1))
        return self.head(z)
