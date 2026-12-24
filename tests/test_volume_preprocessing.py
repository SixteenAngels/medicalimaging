import unittest
import numpy as np
from datasets.volume_preprocessing import resample,normalize

class VolumeTests(unittest.TestCase):
    def test_identity(self):
        v=np.arange(27).reshape(3,3,3)
        out,a=resample(v,np.eye(4),(1,1,1))
        np.testing.assert_allclose(out,v)
        np.testing.assert_allclose(a,np.eye(4))
    def test_mask(self):
        v=np.array([0,2],dtype=np.uint8).reshape(2,1,1)
        out,a=resample(v,np.eye(4),(.5,1,1),mask=True)
        self.assertEqual(out.shape,(3,1,1))
        self.assertEqual(set(np.unique(out)),{0,2})
    def test_normalization(self):
        np.testing.assert_allclose(normalize([-100,0,100],-50,50),[0,.5,1])
