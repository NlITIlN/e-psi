import unittest
from a014_annotation_reference import load_frozen,analyze,anchors
class A014Reference(unittest.TestCase):
    def test_pre_review_anchors(self):
        d,b=load_frozen();r=analyze(d,b,{})
        self.assertEqual((r["unique_narrow_anchors"],r["planned"]),(32,108))
        self.assertEqual(r["fully_qualified_slots"],0)
        self.assertFalse(r["scientific_acceptance"])
        self.assertTrue(all(x["narrow_anchor_match"] is None for x in r["rows"]))
    def test_disputed_compounds_and_omissions(self):
        a=anchors()
        self.assertNotIn(("8b","period",3),a)
        self.assertNotIn(("1.7b","price_gaps",3),a)
        self.assertEqual(a[("8b","average",1)][:2],("M","NA"))
        self.assertEqual(a[("8b","profit_change",2)][:2],("M","NA"))
