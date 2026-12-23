from fractions import Fraction
from unittest import TestCase
from b_runner_dev01 import BASE,sha,strict_json
from friction_protocol_dev98 import assess
from test_friction_protocol_dev98 import fixture,protocol

def normalize(x):
    if isinstance(x,Fraction):return str(x)
    if isinstance(x,frozenset):return sorted(x)
    if isinstance(x,dict):return {k:normalize(v) for k,v in x.items()}
    if isinstance(x,(tuple,list)):return [normalize(v) for v in x]
    return x
class R10Receipt(TestCase):
    def test_exact_frozen_candidate(self):
        raw=(BASE/"evidence/v36_dev98_friction_protocol_candidate.json").read_bytes()
        self.assertEqual(sha(raw),"e5b80ac31719312e97846cffee82b3d58d7b5c54723531dd3a52d0f67e885328")
        d=strict_json(raw)
        self.assertEqual(d["plan"],protocol())
        self.assertEqual(d["records"],fixture())
        self.assertEqual(d["result"],normalize(assess(d["plan"],d["plan_sha256"],d["records"])))
        self.assertEqual((d["completion_patterns"],d["completion_assignments"]),(1092,5460))
        for f,h in d["source_sha256"].items():self.assertEqual(sha((BASE/f).read_bytes()),h)
        self.assertTrue(d["full_horizon_candidate_not_final_policy"])
        self.assertFalse(d["scientific_acceptance"])
