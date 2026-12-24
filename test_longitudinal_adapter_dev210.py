import copy,unittest
from fractions import Fraction as F
from longitudinal_adapter_dev210 import fixture,analyze,sha
from trajectory_dev21 import dp,deltas
class Dev210(unittest.TestCase):
    def test_return_net_zero_path_nonzero(self):
        p,r=fixture();z=analyze(p,r,sha(p));x=z["primary"];self.assertEqual(x["net"],(0,0));self.assertEqual(x["path_mean"],1);self.assertIsNone(x["convergence"]);self.assertEqual(z["delta_path_count"],1)
    def test_conservative_missing_and_attrition(self):
        p,r=fixture()
        r=[x for x in r if not(x["unit"]=="fictional-unit-t" and x["turn"]>=2)]
        r.append(dict(unit="fictional-unit-t",turn=2,status="attrited",category=None))
        z=analyze(p,r,sha(p));self.assertIsNone(z["primary"])
        self.assertEqual(z["turns"][1]["treatment"]["status_counts"]["attrited"],1)
        self.assertEqual(z["turns"][2]["treatment"]["status_counts"]["after_attrition_unobserved"],1)
        self.assertEqual(z["turns"][2]["treatment"]["planned_category_bounds"],[(0,1),(0,1)])
        self.assertEqual(z["delta_path_count"],4)
        s=[deltas(((1,0),0),((1,0),0)),deltas(((0,0),1),((1,0),0)),deltas(((0,0),1),((1,0),0))]
        self.assertEqual({(x["net"],x["path_mean"]) for x in z["joint_paths"]},dp(s))
        with self.assertRaises(ValueError):analyze(p,r+[dict(unit="fictional-unit-t",turn=3,status="observed",category="fictional-a")],sha(p))
    def test_missing_visit_then_return_allowed(self):
        p,r=fixture();z=analyze(p,[x for x in r if not(x["unit"]=="fictional-unit-t" and x["turn"]==2)],sha(p))
        self.assertEqual(z["turns"][1]["treatment"]["status_counts"]["not_observed"],1);self.assertEqual(z["turns"][2]["treatment"]["observed_counts"],(1,0))
    def test_frozen_plan_and_bad_observation(self):
        p,r=fixture();h=sha(p);self.assertEqual(analyze(p,r,h),analyze(p,list(reversed(r)),h))
        q=copy.deepcopy(p);q["axes"].reverse()
        with self.assertRaises(ValueError):analyze(q,r,h)
        for rr in (r+[r[0]],[dict(r[0],turn=True)]+r[1:],[dict(r[0],unit="fictional-unit-external")]+r[1:],[dict(r[0],status="missing")]+r[1:]):
            with self.assertRaises(ValueError):analyze(p,rr,h)
    def test_cap_all_or_none(self):
        p,r=fixture();p["max_delta_paths"]=1;z=analyze(p,[],sha(p));self.assertGreater(z["delta_path_count"],1);self.assertIsNone(z["joint_paths"]);self.assertFalse(z["joint_complete"]);self.assertEqual(z["primary_null_reason"],"resource_cap")
    def test_T1_and_signed_range(self):
        p,r=fixture();p["horizon"]=1;r=[x for x in r if x["turn"]==1]
        z=analyze(p,r,sha(p));self.assertEqual(z["primary"]["net"],(0,0));self.assertIsNone(z["primary"]["path_mean"])
        p,r=fixture();p["horizon"]=2;r=[dict(x) for x in r if x["turn"]<=2]
        for x in r:
            if x["unit"]=="fictional-unit-c":x["category"]="fictional-b" if x["turn"]==1 else "fictional-a"
        z=analyze(p,r,sha(p));self.assertEqual(z["primary"]["net"],(-2,2));self.assertEqual(z["primary"]["path_mean"],2)
    def test_exact_persisted_receipt(self):
        import json,hashlib
        from pathlib import Path
        from static_adapter_dev207 import serial
        root=Path(__file__).resolve().parent;p=root/"evidence/v37_dev210_longitudinal_adapter.json"
        self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),"b1e476945c0b7f9ab6ce8ec88d3fcc9af6ec5bf73725b48bacbcad7a4042ada5")
        d=json.loads(p.read_bytes());p,r=fixture()
        self.assertEqual(p,d["plan"]);self.assertEqual(sha(r),d["complete_response_sha256"])
        self.assertEqual(serial(analyze(p,r,d["plan_sha256"])),d["complete_result"])
        rr=[x for x in r if not(x["unit"]=="fictional-unit-t" and x["turn"]>=2)]+[dict(unit="fictional-unit-t",turn=2,status="attrited",category=None)]
        self.assertEqual(sha(rr),d["attrition_response_sha256"])
        self.assertEqual(serial(analyze(p,rr,d["plan_sha256"])),d["attrition_result"])
        for f,h in d["pins"].items():self.assertEqual(hashlib.sha256((root/f).read_bytes()).hexdigest(),h)
        self.assertEqual(d["historical_ids_closed"],0);self.assertEqual(d["scientific_actual_n"],0)
    def test_negative_convergence_and_correlated_identity(self):
        p,r=fixture();p["horizon"]=2;p["units"].append(dict(id="fictional-unit-t2",arm="treatment"))
        r=[x for x in r if x["turn"]<=2]
        r.extend([dict(unit="fictional-unit-t2",turn=1,status="observed",category="fictional-b"),dict(unit="fictional-unit-t2",turn=2,status="observed",category="fictional-b")])
        z=analyze(p,r,sha(p))
        self.assertEqual(z["primary"]["convergence"],-1)
        self.assertEqual(z["cohort_sizes"],{"treatment":2,"control":1})
if __name__=="__main__":unittest.main()
