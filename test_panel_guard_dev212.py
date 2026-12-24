import copy,hashlib,json,unittest
from fractions import Fraction as F
from pathlib import Path
from panel_guard_dev212 import fixtures,evaluate,sha,finite_coverage
from static_adapter_dev207 import serial
class Dev212(unittest.TestCase):
    def setUp(self):
        self.p,self.x,self.b,self.l,self.c=fixtures();self.h=sha(self.p)
    def ev(self,law=None):
        return evaluate(self.p,self.h,self.x,self.b,law,sha(law) if law else None,"fictional-00" if law else None)
    def test_orientation_box_and_precision(self):
        z=self.ev();self.assertEqual(z["oriented_points"]["fictional-b"],F(4,5))
        self.assertEqual(z["point"],F(2,5));self.assertEqual(z["conditional_box_interval"],(F(1,5),F(3,5)))
        self.assertEqual(z["width"],F(2,5));self.assertFalse(z["conditional_width_within_limit"])
        self.assertEqual(z["practical_distinguishability_relation"],"above");self.assertIsNone(z["empirical_reliability"])
    def test_joint_not_pointwise(self):
        i=self.ev(self.l);c=self.ev(self.c)
        self.assertEqual(i["fictional_coverage"]["marginal_coverage"],c["fictional_coverage"]["marginal_coverage"])
        self.assertEqual(i["fictional_coverage"]["joint_coverage"],F(361,400));self.assertEqual(c["fictional_coverage"]["joint_coverage"],F(19,20))
        self.assertFalse(i["synthetic_joint_demonstration"]);self.assertTrue(c["synthetic_joint_demonstration"])
        self.assertIsNone(c["empirical_reliability"]);self.assertFalse(c["scientific_admission"])
    def test_unknown_axis(self):
        x=dict(self.x);x["fictional-a"]=None;b=dict(self.b);b["fictional-b"]=None
        z=evaluate(self.p,self.h,x,b);self.assertIsNone(z["point"]);self.assertIsNone(z["conditional_box_interval"]);self.assertFalse(z["synthetic_joint_demonstration"])
        z=evaluate(self.p,self.h,x,self.b,self.c,sha(self.c),"fictional-00");self.assertIsNone(z["point"]);self.assertFalse(z["synthetic_joint_demonstration"])
    def test_frozen_orientation_and_exact_roster(self):
        p=copy.deepcopy(self.p);p["axes"]["fictional-b"]="as_is"
        with self.assertRaises(ValueError):evaluate(p,self.h,self.x,self.b)
        with self.assertRaises(ValueError):evaluate(self.p,self.h,{"fictional-a":"1/2"},self.b)
        for v in (["9/10","1/10"],["-1/2","1/2"],["0.1","1"]):
            with self.assertRaises(ValueError):evaluate(self.p,self.h,self.x,dict(self.b,**{"fictional-a":v}))
    def test_evidence_no_flags_no_orphans(self):
        z=self.ev();self.assertFalse(z["synthetic_joint_demonstration"]);self.assertIsNone(z["fictional_coverage"])
        with self.assertRaises(ValueError):evaluate(self.p,self.h,self.x,self.b,None,sha(self.c))
        with self.assertRaises(ValueError):evaluate(self.p,self.h,self.x,self.b,self.c,sha(self.c),"fictional-11")
        l=copy.deepcopy(self.c);l["outcomes"][0]["mass"]="1"
        with self.assertRaises(ValueError):finite_coverage(self.p,self.h,l,sha(l))
        with self.assertRaises(ValueError):finite_coverage(self.p,self.h,l,sha(self.c))
        l=copy.deepcopy(self.c);l["outcomes"][0]["intervals_raw"]["fictional-a"]=None
        z=finite_coverage(self.p,self.h,l,sha(l));self.assertEqual(z["joint_coverage"],0)
    def test_precision_boundary(self):
        # Panel distinction exactly epsilon belongs to at-or-below.
        b={"fictional-a":["3/5","3/5"],"fictional-b":["2/5","2/5"]}
        z=evaluate(self.p,self.h,self.x,b);self.assertEqual(z["practical_distinguishability_relation"],"at_or_below")
        self.assertTrue(z["conditional_width_within_limit"]);self.assertFalse(z["synthetic_joint_demonstration"])
    def test_receipt(self):
        P=Path(__file__).resolve().parent;p=P/"evidence/v37_dev212_panel_guard.json"
        self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),"c81d40e6e35b1c16660addeffad12483e1435f010ea7ee96c5d624b3f46441dc")
        d=json.loads(p.read_bytes())
        for f,h in d["pins"].items():self.assertEqual(hashlib.sha256((P/f).read_bytes()).hexdigest(),h)
        for k,r in (("independent",self.ev(self.l)),("correlated",self.ev(self.c)),("without_evidence",self.ev())):self.assertEqual(serial(r),d[k])
        self.assertEqual(d["historical_ids_closed"],0);self.assertEqual(d["scientific_actual_n"],0)
if __name__=="__main__":unittest.main()
