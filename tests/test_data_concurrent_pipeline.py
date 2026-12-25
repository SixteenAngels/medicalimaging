"""Regression tests for concurrent discovery and training readiness."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from datasets.audit_coverage import audit
from training.readiness_gate import require_ready

class PipelineTests(unittest.TestCase):
    def test_coverage(self):
        anatomy={"groups":{"system":["a","b","c"]}}
        rows=[{"dataset_id":"x","region":"a","labels":[]},{"dataset_id":"y","region":"b","labels":["disease"]},{"dataset_id":"z","region":"c","labels":["normal","abnormal"]}]
        r=audit(anatomy,rows)
        self.assertEqual(r["candidate_region_count"],3)
        self.assertEqual(r["disease_candidate_region_count"],1)
        self.assertEqual(r["reviewed_disease_region_count"],0)
    def test_manifest_binding(self):
        with tempfile.TemporaryDirectory() as d:
            m=Path(d)/"manifest.csv";m.write_text("sample")
            p=Path(d)/"registry.json"
            row=dict(dataset_id="x",task="segmentation",class_ids=["bg","lesion"],review_reference="synthetic-test",manifest_sha256=hashlib.sha256(m.read_bytes()).hexdigest())
            for k in ("training_enabled","annotations_verified","license_reviewed","patient_split_verified","clinical_reviewed"):row[k]=True
            p.write_text(json.dumps({"datasets":[row]}))
            config=dict(reviewed_registry=str(p),manifest=str(m),dataset_id="x",task="segmentation",class_ids=["bg","lesion"])
            require_ready(config)
            m.write_text("changed")
            with self.assertRaises(ValueError):require_ready(config)
if __name__=="__main__":unittest.main()
