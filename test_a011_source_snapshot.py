from pathlib import Path
import tempfile,unittest
from b_runner_dev01 import sha
from a011_source_snapshot import verify,verify_full_snapshot,ROOT,RAW_SHA,PATH
from seen_content_delta_dev11 import verify as delta_verify,evaluate_latest_dev11,SRC_PIN
class SourceSnapshotTests(unittest.TestCase):
    def test_exact_published_source_ledger(self):
        self.assertEqual(sha(PATH.read_bytes()),SRC_PIN)
        d=verify()
        self.assertEqual(d["verified_original"]["sha256"],RAW_SHA)
        self.assertFalse(d["rights"]["full_document_redistribution_cleared"])
        self.assertFalse(d["scientific_admission"])
        self.assertTrue(d["exclude_future_calibration_holdout"])
        self.assertEqual([x["number"] for x in d["source_provenance"]["raw_extraction_artifacts"]],["7,000,000","204,000","240,000"])
    def test_invalid_full_source_fails(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"candidate.pdf";p.write_bytes(b"%PDF-1.7\n")
            with self.assertRaises(ValueError):verify_full_snapshot(p)
    def test_known_seen_provenance_multiple_routes(self):
        d=verify();c=d["candidate"]
        other=dict(c,root="unrelated_candidate",aliases=[],source_urls=[],source_text="Different closed dossier.",template_ids=["new-template"],template_skeleton="New skeleton.")
        self.assertFalse(evaluate_latest_dev11(other)["excluded"])
        for patch in ({"root":ROOT},{"source_urls":[d["verified_original"]["source_url"]+"?utm_source=abc"]},
                      {"source_text":d["selected_summary"]},{"template_ids":["usgs_mcs_annual_commodity_profile"]},
                      {"source_snapshot_sha256":RAW_SHA}):
            self.assertIn(ROOT,evaluate_latest_dev11(dict(other,**patch))["direct_collisions"])
        self.assertFalse(evaluate_latest_dev11(other)["admitted"])
    def test_append_count_and_prior_immutability(self):
        d=delta_verify()
        self.assertEqual((d["known_roots"],d["known_components"]),(46,45))
        self.assertFalse(d["independence_claimed"])
        self.assertFalse(d["scientific_acceptance"])
if __name__=="__main__":unittest.main()