import unittest,json
from pathlib import Path
from fractions import Fraction as F
from c_live_descriptive import join, analyze, bounds, linear_interval
ROOT=Path(__file__).parent
class TestCLiveDescriptive(unittest.TestCase):
    def setUp(self):
        src=json.loads((ROOT/"evidence/v36_c_live_2026-12-22.json").read_bytes())
        rec=json.loads((ROOT/"evidence/v36_c_live_annotations_2026-12-22.json").read_bytes())
        self.rows=join(src,rec)
    def test_planned_family_cell_denominators(self):
        self.assertEqual(len(self.rows),64)
        res=analyze(self.rows)
        for model in res["models"].values():
            for mode in model.values():
                self.assertEqual(len(mode["cells"]),8)
                for cell in mode["cells"].values():
                    self.assertEqual(cell["n"],4)
                    self.assertEqual(cell["loss"]+cell["unknown"]+cell["retained"],4)
    def test_unknown_not_loss_or_retained(self):
        self.assertEqual(bounds([0,1,None,None])["interval"],(F(1,4),F(3,4)))
    def test_signed_contrast_bounds(self):
        g={"a":bounds([1,None]),"b":bounds([0,None])}
        self.assertEqual(linear_interval(g,{"a":F(1),"b":F(-1)}),(F(0),F(1)))
    def test_no_vote_relabel_on_disagreement(self):
        r=analyze(self.rows)
        self.assertLess(r["agreement"]["retained"],64)
        self.assertGreater(len(r["disagreements"]),0)
        self.assertGreater(sum(c["unknown"] for m in r["models"].values() for c in m["unanimous_conservative"]["cells"].values()),0)
    def test_incomplete_vote_rejected(self):
        self.rows[0]["votes"].pop(next(iter(self.rows[0]["votes"])))
        with self.assertRaises(ValueError):analyze(self.rows)

