import unittest
from unittest.mock import patch
import source_screen_dev97 as d
import nara_fy24_source_dev97 as n
import dev78_eia_linked_reference as e
from b_runner_dev01 import sha

class Dev97Screen(unittest.TestCase):
    def setUp(self):
        self.prior=dict(excluded=False,direct_collisions=[],linked_collisions=[],
                        admitted=False,independence_verified=False)
        self.new=dict(root="synthetic-fresh-root",aliases=[],source_urls=[],
            source_text="synthetic unknown source",template_ids=["fresh-template"],
            template_skeleton="new synthetic skeleton",lineage_reviewed=True)
    def test_actual_complete_pinned_receipt(self):
        z=d.verify_screen()
        self.assertEqual(sha(d.SCREEN.read_bytes()),d.PIN)
        self.assertEqual(z["elapsed_seconds"],437.071)
        self.assertEqual(z["before"]["tracked_fingerprint"],
             "224f45d798b8d296763da904ec8f716660fede1a15371e7b0c780d90212c4c11")
        self.assertEqual(z["prior_dev77"],self.prior)
        self.assertFalse(z["known_artifact_collision"])
    def test_actual_source_reservations_and_containment(self):
        for c in (n.candidate(),e.candidate()):
            for x in (dict(self.new,root=c["root"]),dict(self.new,source_urls=c["source_urls"]),
                      dict(self.new,source_snapshot_sha256=c["source_snapshot_sha256"].upper()),
                      dict(self.new,template_ids=c["template_ids"]),
                      dict(self.new,source_text="prefix "+c["source_text"]+" suffix"),
                      dict(self.new,template_skeleton="prefix "+c["template_skeleton"]+" suffix")):
                z=d.apply_reservations(x,self.prior)
                self.assertIn(c["root"],z["direct_collisions"])
                self.assertTrue(z["excluded"])
                self.assertFalse(z["admitted"])
                self.assertFalse(z["independence_verified"])
                if c["root"]==e.VARIANT:
                    self.assertIn(e.ROOT,z["linked_collisions"])
    def test_direct_precedence_no_false_admission(self):
        self.assertEqual(d.apply_reservations(self.new,self.prior),self.prior)
        prior=dict(self.prior,excluded=True,direct_collisions=[e.ROOT],linked_collisions=[e.VARIANT,"other"])
        r=d.apply_reservations(e.candidate(),prior)
        self.assertEqual(r["direct_collisions"],sorted([e.ROOT,e.VARIANT]))
        self.assertEqual(r["linked_collisions"],["other"])
        with patch.object(d.old,"screen",return_value=self.prior) as mocked:
            self.assertEqual(d.screen(self.new),self.prior)
            mocked.assert_called_once_with(self.new)
