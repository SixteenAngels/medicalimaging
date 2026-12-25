import unittest
from datasets.concurrent_work_queue import plan

class WorkQueueTests(unittest.TestCase):
    def test_stages(self):
        anatomy={"groups":{"system":["a","b"]}}
        rows=[dict(dataset_id="unverified",region="a",labels=["disease"]),
              dict(dataset_id="authorized",region="a",labels=["disease"],license_reviewed=True,download_authorized=True,verified_artifact_url="https://example.org/data"),
              dict(dataset_id="downloaded",region="a",labels=["disease"]),
              dict(dataset_id="exported",region="a",labels=["disease"])]
        receipts=[dict(dataset_id="downloaded",export_verified=False),dict(dataset_id="exported",export_verified=True)]
        q=plan(anatomy,rows,receipts)
        self.assertEqual(q["discovery"],["b"])
        self.assertEqual(q["verification"],["unverified"])
        self.assertEqual(q["acquisition"],["authorized"])
        self.assertEqual(q["preprocessing"],["downloaded"])
        self.assertEqual(q["training_review"],["exported"])
        self.assertEqual(q["training"],[])
if __name__=="__main__":unittest.main()
