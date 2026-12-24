import unittest
import tempfile
from pathlib import Path
import sys
import zipfile
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "datasets"))
from split_patients import assign
from extract_zip import extract
from validate_registry import validate

class DataPipelineTests(unittest.TestCase):
    def test_patient_group(self):
        rows = list(assign([{"patient_id":"p1"}, {"patient_id":"p1"}]))
        self.assertEqual(rows[0]["split"], rows[1]["split"])
    def test_missing_patient(self):
        with self.assertRaises(ValueError):
            list(assign([{"patient_id":""}]))
    def test_registry_rejects_unverified(self):
        self.assertTrue(validate({"dataset_id":"demo","training_enabled":False}))
    def test_zip_traversal(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            with zipfile.ZipFile(root/"bad.zip","w") as z:
                z.writestr("../escape.txt","bad")
            with self.assertRaises(ValueError):
                extract(root/"bad.zip",root/"out",1024)
            self.assertFalse((root/"out").exists())
    def test_zip_valid(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            with zipfile.ZipFile(root/"ok.zip","w") as z:
                z.writestr("folder/image.txt","sample")
            extract(root/"ok.zip",root/"out",1024)
            self.assertEqual((root/"out/folder/image.txt").read_text(),"sample")

if __name__ == "__main__":
    unittest.main()
