import unittest
from inference.ensemble import combine

class EnsembleTests(unittest.TestCase):
    def setUp(self):
        self.p=dict(class_ids=["a","b"],task="single_label",region="brain",modality_id="mri",sample_id="s1",evaluation_reviewed=True,scores=[.8,.2])
    def test_weighted(self):
        q=dict(self.p,scores=[.4,.6])
        self.assertAlmostEqual(combine([self.p,q],[3,1])["scores"][0],.7)
    def test_mismatch(self):
        with self.assertRaises(ValueError):combine([self.p,dict(self.p,sample_id="s2")],[1,1])
    def test_unreviewed(self):
        with self.assertRaises(ValueError):combine([dict(self.p,evaluation_reviewed=False)],[1])
    def test_invalid(self):
        with self.assertRaises(ValueError):combine([dict(self.p,scores=[.8,.8])],[1])
