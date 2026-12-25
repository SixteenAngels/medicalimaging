import unittest
from ontology.finalize_phase3 import audit
from ontology.combine_phase3 import combine
from ontology.reconcile_seeds import reconcile

class Phase3Tests(unittest.TestCase):
    def test_synonym_scope(self):
        concepts=[{"class_id":"MONDO:1","name":"Example","synonym_raw":['"Exact alias" EXACT []','"Broad alias" BROAD []']}]
        rows=list(reconcile([{"name":"Exact alias"},{"name":"Broad alias"}],concepts))
        self.assertEqual(rows[0]["candidate_ontology_ids"],["MONDO:1"])
        self.assertEqual(rows[1]["candidate_ontology_ids"],[])
        self.assertEqual(rows[1]["nonexact_candidate_ids"],["MONDO:1"])
    def test_evidence_separation(self):
        base=[{"class_id":"MONDO:1","anatomical_regions":["brain"]}]
        phen=[{"class_id":"MONDO:1","anatomical_regions":["lungs"]}]
        row=list(combine(base,[],phen))[0]
        self.assertEqual(row["anatomical_regions"],["brain"])
        self.assertEqual(row["candidate_regions"],["brain","lungs"])
        self.assertFalse(row["training_enabled"])
    def test_dispositions(self):
        anatomy={"groups":{"a":["brain","trauma"]}}
        rows=[{"class_id":"1","candidate_regions":["brain"]},{"class_id":"2","candidate_regions":[],"systemic_candidates":[{"region":"trauma"}]},{"class_id":"3","candidate_regions":[]}]
        self.assertEqual([r["disposition"] for r in audit(rows,anatomy)],["anatomical_candidate","systemic_candidate_only","insufficient_evidence"])
    def test_invalid_region(self):
        with self.assertRaises(ValueError):
            list(audit([{"class_id":"1","candidate_regions":["invalid"]}],{"groups":{"a":["brain"]}}))
    def test_duplicate(self):
        row={"class_id":"1","candidate_regions":[]}
        with self.assertRaises(ValueError):
            list(audit([row,row],{"groups":{"a":["brain"]}}))

if __name__=="__main__":unittest.main()
