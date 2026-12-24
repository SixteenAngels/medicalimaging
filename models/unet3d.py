"""Configurable 3D U-Net with optional attention-gated skip connections."""
import torch
from torch import nn
import torch.nn.functional as F

def block(a,b):
    return nn.Sequential(nn.Conv3d(a,b,3,padding=1),nn.GroupNorm(1,b),nn.ReLU(inplace=True),
                         nn.Conv3d(b,b,3,padding=1),nn.GroupNorm(1,b),nn.ReLU(inplace=True))

class UNet3D(nn.Module):
    def __init__(self,in_channels,num_classes,widths=(16,32,64,128),attention=False):
        super().__init__()
        if num_classes<1 or len(widths)<2 or min(widths)<1:
            raise ValueError("Invalid architecture")
        self.enc=nn.ModuleList(block(a,b) for a,b in zip((in_channels,*widths[:-1]),widths))
        self.dec=nn.ModuleList(block(a+b,b) for a,b in zip(widths[:0:-1],widths[-2::-1]))
        self.gates=nn.ModuleList(nn.Sequential(nn.Conv3d(a+b,b,1),nn.ReLU(),nn.Conv3d(b,1,1),nn.Sigmoid())
            if attention else nn.Identity() for a,b in zip(widths[:0:-1],widths[-2::-1]))
        self.attention=attention
        self.head=nn.Conv3d(widths[0],num_classes,1)
    def forward(self,x):
        skips=[]
        for i,layer in enumerate(self.enc):
            if i:
                x=F.max_pool3d(x,2)
            x=layer(x)
            skips.append(x)
        for layer,gate,skip in zip(self.dec,self.gates,reversed(skips[:-1])):
            x=F.interpolate(x,size=skip.shape[2:],mode="trilinear",align_corners=False)
            if self.attention:
                skip=skip*gate(torch.cat((x,skip),dim=1))
            x=layer(torch.cat((x,skip),dim=1))
        return self.head(x)
