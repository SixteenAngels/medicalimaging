import csv
import json
import tempfile
import unittest
from pathlib import Path
from datasets.adapt_annotations import adapt
from datasets.audit_coverage import audit

class DatasetPreparationTests(unittest.TestCase):
    def test_adapter(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            source=root/"input.csv"
            source.write_text("image,patient,disease\na.png,p1,tumor\n")
            output=root/"output.csv"
            self.assertEqual(adapt(source,{"tumor":"MONDO:test"},output,"image","patient","disease"),1)
            with output.open() as f:
                self.assertEqual(next(csv.DictReader(f))["label"],"MONDO:test")
            with self.assertRaises(ValueError):
                adapt(source,{"other":"MONDO:test"},root/"bad.csv","image","patient","disease")
    def test_coverage(self):
        result=audit({"groups":{"test":["brain","lungs"]}},[{"dataset_id":"a","region":"brain","training_enabled":False}])
        self.assertEqual(result["regions_without_candidates"],["lungs"])
        self.assertEqual(result["enabled_dataset_count"],0)
