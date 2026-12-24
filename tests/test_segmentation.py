import unittest
import torch
from models.unet3d import UNet3D
from training.segmentation_loss import segmentation_loss
from inference.sliding_window import predict

class SegmentationTests(unittest.TestCase):
    def test_forward_backward(self):
        for attention in (False,True):
            model=UNet3D(1,3,widths=(4,8),attention=attention)
            x=torch.randn(1,1,8,8,8)
            y=torch.randint(0,3,(1,8,8,8))
            logits=model(x)
            self.assertEqual(logits.shape,(1,3,8,8,8))
            loss=segmentation_loss(logits,y)
            self.assertTrue(torch.isfinite(loss))
            loss.backward()
            self.assertTrue(any(p.grad is not None for p in model.parameters()))
    def test_sliding_window(self):
        model=torch.nn.Conv3d(1,2,1)
        x=torch.randn(1,1,9,11,13)
        expected=model(x)
        actual=predict(model,x,(6,6,6),.5)
        torch.testing.assert_close(actual,expected)
        self.assertTrue(model.training)
    def test_ignored_voxels(self):
        logits=torch.randn(1,2,2,2,2)
        target=torch.full((1,2,2,2),-100,dtype=torch.long)
        with self.assertRaises(ValueError):
            segmentation_loss(logits,target)
