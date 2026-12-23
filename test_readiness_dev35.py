import unittest
from readiness_dev35 import check,checks,TECH,SCI,HIST,SUCCESSOR
class ReadinessDev35(unittest.TestCase):
    def test_strict_trace_choice(self):
        e={k:True for k in TECH+SCI+HIST+SUCCESSOR}
        e[HIST[0]]=False;e[HIST[1]]=None
        r=check(e);self.assertEqual(r["trace_route"],"successor")
        self.assertTrue(r["methodological_readiness_candidate"])
        self.assertFalse(r["historical_completion_claimed"])
        self.assertFalse(r["operational_release"]);self.assertFalse(r["holdout_access"])
    def test_unverified_not_pass(self):
        e={k:True for k in TECH+SCI+HIST+SUCCESSOR}
        e["human_reference_established"]=None
        self.assertFalse(check(e)["methodological_readiness_candidate"])
        e["human_reference_established"]=1
        with self.assertRaises(ValueError):check(e)
    def test_exhaustive(self):
        d=checks();self.assertEqual(d["fixtures"],6575)
        self.assertFalse(d["lock_only_current_example"]["methodological_readiness_candidate"])
