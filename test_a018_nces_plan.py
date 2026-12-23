import unittest
from fractions import Fraction as F
import a018_nces_local_plan as p
import a018_nces_source_candidate as s
from b_runner_dev01 import sha,strict_json
class PlanTests(unittest.TestCase):
    def test_frozen_plan(self):
        rows,key,m=p.load();self.assertEqual(len(rows),12);self.assertEqual(len({r['dispatch_id'] for r in rows}),12);self.assertEqual(sum(map(len,key.values())),24);self.assertFalse(m['scientific_acceptance'])
        self.assertTrue(all(r['payload']['cache_prompt'] is False for r in rows))
    def test_source_pins(self):
        a=s.verify();self.assertEqual(a['raw_pdf_sha256'],s.RAW_SHA);self.assertFalse(a['scientific_admission']);self.assertFalse(a['lineage']['independence_verified']);self.assertEqual(a['lineage']['composite_family_count'],1)
    def test_exact_oracles(self):
        self.assertTrue(p.verify_math());self.assertEqual(F(900,1030),F(90,103));self.assertEqual(round(F(900,1030)*100,2),F('87.38'));self.assertEqual(F(7,80)*100,F('8.75'))
    def test_format_explicit(self):
        q=p.cases();self.assertIn('exact reduced fraction',q['toy_adjustment']['question']);self.assertIn('rounded to two decimal places',q['toy_adjustment']['question']);self.assertIn('percentage points AND',q['displayed_change']['question']);self.assertIn('unrounded relative change',q['displayed_change']['question'])
    def test_seen_delta(self):
        self.assertEqual(p.seen_build(),strict_json(p.path('seen_delta').read_bytes()));self.assertFalse(p.seen_build()['independence_claimed'])
if __name__=='__main__':unittest.main()
