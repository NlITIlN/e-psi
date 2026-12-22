import unittest
from b_new_structure_dispatch_dev07 import load,MODELS,ROOTS,B_ARMS,manifest
class NewStructureDispatchTests(unittest.TestCase):
    def test_pinned_roster(self):
        p,k,m=load()
        self.assertEqual(len(p),36);self.assertEqual(len(k),36)
        self.assertEqual(m["plan_sha256"],"20cb6f04fa405c27841669ff165a692d80b9681867bf2f9afb06d7b622ba1c27")
        self.assertEqual(m["oracle_sha256"],"ec2d3d57cf3dac34e09d0af1830e5f2a146d9b2067416377c48f6c4f57e72540")
        self.assertFalse(m["scientific_acceptance"])
    def test_oracle_and_neutrals(self):
        p,k,m=load()
        values={(r["model"],r["root"],r["arm"]):v["grid"] for r,v in zip(p,k)}
        for model in MODELS:
            for root,target in zip(ROOTS,[("9/20","1/4","3/10"),("4/5","3/10","2/5")]):
                self.assertEqual(tuple(values[model,root,a] for a in B_ARMS),target[:2]+(target[2],)*7)
        self.assertEqual({r["payload"]["temperature"] for r in p},{0})
        self.assertEqual({r["payload"]["seed"] for r in p},{42})
        self.assertTrue(all(not r["payload"]["cache_prompt"] for r in p))
if __name__=="__main__":unittest.main()
