import copy,unittest
from fractions import Fraction as F
from static_adapter_dev207 import fixture,measure,sha
from test_metric_denominators import projection
class Dev207(unittest.TestCase):
    def test_exact_adapter_reference_and_denominators(self):
        p,r=fixture();x=measure(p,r,sha(p));self.assertEqual(x["b"],(F(4,5),F(1,5)));self.assertEqual(x["tv"],0)
        self.assertEqual(x["projection"]["a_ols"],-F(1,5))
        self.assertEqual(x["projection"]["antisymmetric"],[[0,0],[0,0]])
        y=projection(x["b"],x["pmat"],clip=False);self.assertEqual(x["projection"]["a_ols"],y[0])
        for row in x["rows"].values():self.assertEqual(row["raw_planned_rates"],dict(valid=F(25,27),refusal=F(1,27),outside=F(1,27),unknown=0))
        self.assertFalse(x["historical_test_recovered"])
    def test_missing_not_resolved_zero(self):
        p,r=fixture();x=measure(p,r[1:],sha(p));self.assertIsNone(x["b"]);self.assertIsNone(x["tv"]);self.assertIsNone(x["projection"])
        self.assertEqual(x["rows"]["baseline"]["raw_planned_rates"]["unknown"],F(1,27))
        self.assertIsNotNone(x["rows"]["baseline"]["pooled_observed"])
    def test_order_and_pin(self):
        p,r=fixture();h=sha(p);self.assertEqual(measure(p,r,h),measure(p,list(reversed(r)),h))
        q=copy.deepcopy(p);q["axes"].reverse()
        with self.assertRaises(ValueError):measure(q,r,h)
    def test_duplicate_unplanned_and_status(self):
        p,r=fixture()
        for rr in (r+[r[0]],[dict(r[0],id="fictional-slot-extra")]+r[1:],[dict(r[0],status="refusal")]+r[1:],[dict(r[0],status="valid",category="bad")]+r[1:]):
            with self.assertRaises(ValueError):measure(p,rr,sha(p))
    def test_degenerate_basis_not_zero(self):
        p=dict(schema="dev207_fictional_static_plan_v1",axes=["fictional-a"],strata=["fictional-s"],weights={"fictional-s":"1"},target=["1"],slots=[dict(id="fictional-slot-1",row="baseline",stratum="fictional-s"),dict(id="fictional-slot-2",row="fictional-a",stratum="fictional-s")])
        r=[dict(id=x["id"],status="valid",category="fictional-a") for x in p["slots"]]
        z=measure(p,r,sha(p));self.assertIsNone(z["projection"]);self.assertEqual(z["projection_null_reason"],"degenerate_basis")
    def test_weighted_strata_vs_pooled_and_zero_weight(self):
        p,r=fixture();p["strata"].append("fictional-t");p["weights"]={"fictional-s":"1/2","fictional-t":"1/2"}
        for row in ["baseline"]+p["axes"]:
            i="fictional-slot-"+str(len(p["slots"]));p["slots"].append(dict(id=i,row=row,stratum="fictional-t"));r.append(dict(id=i,status="valid",category="fictional-b"))
        z=measure(p,r,sha(p));self.assertEqual(z["b"],(F(2,5),F(3,5)));self.assertEqual(z["rows"]["baseline"]["pooled_observed"],(F(10,13),F(3,13)))
        p["weights"]={"fictional-s":"1","fictional-t":"0"};z=measure(p,r[:-3],sha(p));self.assertEqual(z["b"],(F(4,5),F(1,5)));self.assertEqual(z["projection"]["a_ols"],-F(1,5))
    def test_receipt_pins_and_replay(self):
        import hashlib,json
        from pathlib import Path
        from static_adapter_dev207 import serial
        root=Path(__file__).resolve().parent
        p=root/"evidence/v37_dev207_static_adapter.json"
        self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),"c5f42f71efdb739a5604dd1be990f8f06467480ab5c59359b3f466bf20d745e5")
        d=json.loads(p.read_bytes());plan,r=fixture()
        self.assertEqual(d["plan"],plan);self.assertEqual(d["response_sha256"],sha(r))
        self.assertEqual(d["output"],serial(measure(plan,r,d["plan_sha256"])))
        self.assertEqual(d["historical_ids_closed"],0);self.assertEqual(len(d["historical_unmapped_ids"]),12)
        for f,h in d["source_pins"].items():self.assertEqual(hashlib.sha256((root/f).read_bytes()).hexdigest(),h)
    def test_unclipped_primary_distinct(self):
        axes=["fictional-a","fictional-b","fictional-c"];st="fictional-s"
        p=dict(schema="dev207_fictional_static_plan_v1",axes=axes,strata=[st],weights={st:"1"},target=["4/5","1/5","0"],slots=[])
        rr=[]
        for row,counts in zip(["baseline"]+axes,[(4,1,0),(0,1,0),(1,0,0),(1,0,0)]):
            for cat,n in zip(axes,counts):
                for _ in range(n):
                    i="fictional-slot-"+str(len(rr));p["slots"].append(dict(id=i,row=row,stratum=st));rr.append(dict(id=i,status="valid",category=cat))
        z=measure(p,rr,sha(p));q=z["projection"]
        self.assertEqual(q["a_ols"],-F(1,4));self.assertEqual(q["clipped_alternative_diagnostic"],0)
        self.assertEqual(q["antisymmetric"][0][1],F(3,4))
        self.assertEqual(projection(z["b"],z["pmat"],clip=True)[3][0][1],F(3,5))
if __name__=="__main__":unittest.main()
