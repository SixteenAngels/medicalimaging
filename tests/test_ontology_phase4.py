import unittest
from ontology.modality_compatibility import compatible,multimodal
from ontology.validate_phase4 import validate
import json
from pathlib import Path

class Phase4Tests(unittest.TestCase):
    def test_taxonomy(self):
        root=Path(__file__).resolve().parents[1]/"ontology"
        self.assertGreater(validate(json.loads((root/"modalities.json").read_text()),json.loads((root/"imaging_protocols.json").read_text()))["protocols"],0)
    def test_compatibility(self):
        row=dict(modality_id="MRI",representation="3D",task="segmentation",class_ids=["MONDO:1"])
        self.assertTrue(compatible(row,row)["metadata_compatible"])
        self.assertFalse(compatible(row,dict(row,modality_id="CT"))["metadata_compatible"])
        self.assertFalse(compatible(row,row)["training_enabled"])
    def test_multimodal(self):
        rows=list(multimodal([{"class_id":"MONDO:1","modality_candidates":[{"modality_id":"CT"},{"modality_id":"MRI"}]}]))
        self.assertIsNone(rows[0]["joint_acquisition_required"])
        self.assertFalse(rows[0]["training_enabled"])

    def test_router(self):
        from inference.model_router import select_compatible
        req=dict(region="brain",modality_id="MRI",representation="3D",task="segmentation",class_ids=["MONDO:1"])
        model=dict(req,research_enabled=True,checkpoint="example.pt",architecture="unet3d")
        self.assertEqual(select_compatible([model],req),model)
        with self.assertRaises(ValueError):select_compatible([dict(model,research_enabled=False)],req)
        with self.assertRaises(ValueError):select_compatible([model,model],req)

    def test_fusion(self):
        from ontology.research_acquisition import fusion
        a=dict(patient_id="p",encounter_id="e",split="train",modality_id="MRI",representation="3D")
        b=dict(a,modality_id="CT")
        self.assertEqual(fusion([a,b])["candidate_strategy"],"late_feature_fusion")
        self.assertFalse(fusion([a,dict(b,patient_id="q")])["eligible"])
        self.assertFalse(fusion([a,dict(b,split="test")])["eligible"])
        self.assertFalse(fusion([a,b])["training_enabled"])
