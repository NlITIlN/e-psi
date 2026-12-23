from unittest import TestCase
from b_runner_dev01 import BASE,sha,strict_json
from friction_schedule_dev100 import analyze,iid_refusal_comparison,F
from test_friction_joint_dev99 import peer_case
from test_friction_joint_dev99_receipt import norm
class Dev100Receipt(TestCase):
    def test_exact_persisted_schedule_alternatives(self):
        raw=(BASE/"evidence/v36_dev100_schedule_candidate.json").read_bytes()
        self.assertEqual(sha(raw),"63a6067d84153c092982208a705ac4dad852576059536a0996267a011046cb03")
        d=strict_json(raw);p,rows=peer_case()
        self.assertEqual((d["plan"],d["records"]),(p,rows))
        for x in d["results"].values():
            self.assertEqual(x["result"],norm(analyze(p,d["base_plan_sha256"],rows,x["schedule"],x["result"]["schedule_sha256"])))
        self.assertEqual(d["counterexamples"]["coincident_R_U"],norm(iid_refusal_comparison([F(1,2),0,0,F(1,2)],3)))
        self.assertEqual(d["counterexamples"]["independent_R_U"],norm(iid_refusal_comparison([F(1,4)]*4,3)))
        for f,h in d["source_sha256"].items():self.assertEqual(sha((BASE/f).read_bytes()),h)
        self.assertFalse(d["scientific_acceptance"])
