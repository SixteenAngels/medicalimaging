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

    def test_end_to_end_training(self):
        import tempfile
        import csv
        import numpy as np
        from pathlib import Path
        from training.train_segmentation import train
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            rows=[]
            for i,split in enumerate(("train","val","test")):
                image=np.zeros((8,8,8),dtype=np.float32)
                image[2:6,2:6,2:6]=1
                mask=image.astype(np.int64)
                np.save(root/f"image{i}.npy",image)
                np.save(root/f"mask{i}.npy",mask)
                rows.append(dict(image_path=f"image{i}.npy",mask_path=f"mask{i}.npy",patient_id=f"synthetic{i}",split=split))
            manifest=root/"manifest.csv"
            with manifest.open("w",newline="") as f:
                writer=csv.DictWriter(f,fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
            output=root/"trained"
            history=train(dict(research_only=True,class_ids=["background","synthetic_cube"],
                manifest=str(manifest),root=str(root),output=str(output),widths=[4,8],
                epochs=1,patience=1,device="cpu"))
            self.assertEqual(len(history),1)
            self.assertTrue((output/"best.pt").is_file())
            self.assertTrue((output/"history.json").is_file())

    def test_transformer_unet(self):
        from models.transformer_unet3d import TransformerUNet3D
        model=TransformerUNet3D(1,3,width=4,heads=2,layers=1,max_tokens=8)
        output=model(torch.randn(1,1,8,8,8))
        self.assertEqual(output.shape,(1,3,8,8,8))
        output.mean().backward()
        self.assertTrue(any(p.grad is not None for p in model.transformer.parameters()))
        with self.assertRaises(ValueError):
            model(torch.randn(1,1,12,12,12))
