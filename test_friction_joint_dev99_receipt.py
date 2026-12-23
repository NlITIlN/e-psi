from fractions import Fraction
from unittest import TestCase
from b_runner_dev01 import BASE,sha,strict_json
from friction_joint_dev99 import from_dev98,first_useful_distribution
from friction_protocol_dev98 import assess
from test_friction_joint_dev99 import peer_case
def norm(x):
    if isinstance(x,Fraction):return str(x)
    if isinstance(x,frozenset):return sorted(x)
    if isinstance(x,dict):return {k:norm(v) for k,v in x.items()}
    if isinstance(x,(tuple,list)):return [norm(v) for v in x]
    return x
class Dev99Receipt(TestCase):
    def test_exact_frozen_public_example(self):
        raw=(BASE/"evidence/v36_dev99_joint_friction_candidate.json").read_bytes()
        self.assertEqual(sha(raw),"4d31f3af56daafafb53971a6fa4b7549ff71dc19699d6963669586acfade1410")
        d=strict_json(raw)
        self.assertEqual(sha(d["generic_prompt"].encode()),d["generic_prompt_sha256"])
        p,rows=peer_case()
        self.assertEqual((d["plan"],d["records"]),(p,rows))
        self.assertEqual(d["dev98_reference"],norm(assess(p,d["plan_sha256"],rows)))
        self.assertEqual(d["joint_result"],norm(from_dev98(p,d["plan_sha256"],rows)))
        self.assertEqual(d["alternative_target_only_hypothetical"],
             norm(first_useful_distribution([(4,),(2,3,4),(2,),(1,2)],3)))
        for f,h in d["source_sha256"].items():self.assertEqual(sha((BASE/f).read_bytes()),h)
        self.assertEqual(d["reviewer_observations"][0]["responses"],2)
        self.assertFalse(d["reviewer_observations"][0]["comparison_preference_selected"])
        self.assertIn("streaming",d["reviewer_observations"][2]["status"])
        self.assertFalse(d["scientific_acceptance"])
