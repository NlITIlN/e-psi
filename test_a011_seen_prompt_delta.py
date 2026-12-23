from a011_local_plan import load,ROOT
from a011_source_snapshot import candidate
from a011_seen_prompt_delta import verify,evaluate_latest_a011,PLAN_PIN
import unittest
class A011SeenPromptTests(unittest.TestCase):
    def test_exact_fingerprint_exclusion(self):
        p,_,m=load();d=verify()
        self.assertEqual(m["plan_sha256"],PLAN_PIN)
        self.assertEqual(len(d["normalized_prompt_sha256"]),6)
        c=dict(candidate(),root="new",aliases=[],source_urls=[],source_text="New facts",template_ids=["new-template"],template_skeleton=p[0]["payload"]["messages"][0]["content"])
        self.assertIn(ROOT,evaluate_latest_a011(c)["direct_collisions"])
        self.assertFalse(d["independence_claimed"])
        self.assertEqual((d["known_roots"],d["known_components"]),(46,45))
if __name__=="__main__":unittest.main()