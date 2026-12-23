from fractions import Fraction as F
import unittest
from a011_local_plan import load,cases,path,ROOT
from b_runner_dev01 import sha
class A011PlanTests(unittest.TestCase):
    def test_exact_oracles_distinct_scopes(self):
        c,k=cases()
        self.assertEqual(len(c),6)
        self.assertEqual(sum(len(x["slots"]) for x in c.values()),16)
        self.assertEqual((F(240000)-204000)/204000*100,F(300,17))
        self.assertEqual(F(7000000,8900000),F(70,89))
        self.assertEqual(F(88000,240000),F(11,30))
        self.assertTrue(all(x["root"]==ROOT for x in c.values()))
        self.assertNotIn("price assessments",next(iter(c.values()))["dossier"])
    def test_plan_pins_roster_and_no_weight_updates(self):
        p,k,m=load()
        self.assertEqual(sha(path("plan").read_bytes()),m["plan_sha256"])
        self.assertEqual(len({x["dispatch_id"] for x in p}),12)
        self.assertEqual((m["unique_slots_planned"],m["provider_votes_planned"]),(32,96))
        self.assertEqual(m["quote_contract"],"standalone_sufficient_exact_span")
        self.assertFalse(m["scientific_acceptance"])
        self.assertFalse(m["model_training"])
        self.assertTrue(all(x["payload"]["cache_prompt"] is False for x in p))
if __name__=="__main__":unittest.main()