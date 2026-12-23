from fractions import Fraction as F
from itertools import product
import unittest
from statistical_applicability_dev95 import REQUIRED,assess,digest,freeze,review_claim
from r13_exact_reference import fpr_missing_verdict_sensitivity
from r13_calibration_contract import finite_threshold,marginal_rank

BASIS="a"*64
def scope(method,n=6,edges=(),nodes=None,units=None):
    nodes=nodes if nodes is not None else ["f"+str(i) for i in range(n)]
    units=units if units is not None else [("u"+str(i),"f"+str(i)) for i in range(n)]
    return freeze(method,units,nodes,edges,
        {"cap":"1/2","tail":"1/20"} if method=="fpr" else {"q":"1/3","smoothed":True})
def claims(s,values=None):
    return {k:review_claim(s,v,None if v is None else BASIS)
        for k,v in zip(REQUIRED[s["method"]],values if values is not None else
        [True]*len(REQUIRED[s["method"]]))}
def evaluate(s,o,c=None,finalized=True):
    return assess(s,digest(s),o,claims(s) if c is None else c,finalized=finalized)

class StatisticalApplicability(unittest.TestCase):
    def test_tri_state_all_combinations(self):
        for method in REQUIRED:
            s=scope(method)
            o=[("u"+str(i),False if method=="fpr" else 0) for i in range(6)]
            for states in product((False,None,True),repeat=len(REQUIRED[method])):
                v=evaluate(s,o,claims(s,states))
                expected="blocked" if False in states else "unverified" if None in states else "conditional_reference_only"
                self.assertEqual(v["status"],expected)
                self.assertEqual(v["arithmetic_result"] is not None,expected=="conditional_reference_only")
                self.assertFalse(any(v[k] for k in ("independence_verified_by_code","authenticated_review",
                    "operational_release","calibration_access","holdout_access","scientific_acceptance","model_training")))
    def test_linked_components_and_unknown_independence(self):
        for method in REQUIRED:
            options=[(("f0","f1"),), (("f0","bridge"),("bridge","f1"))]
            for edges in options:
                s=scope(method,edges=edges,nodes=["f"+str(i) for i in range(6)]+["bridge"])
                r=evaluate(s,[("u"+str(i),False if method=="fpr" else 0) for i in range(6)])
                self.assertEqual(r["status"],"blocked")
                self.assertEqual(r["collisions"],(("u0","u1"),))
                self.assertIsNone(r["arithmetic_result"])
            s=scope(method)
            r=evaluate(s,[("u"+str(i),False if method=="fpr" else 0) for i in range(6)],
                claims(s,[None]*len(REQUIRED[method])))
            self.assertEqual(r["status"],"unverified")
            self.assertFalse(r["collisions"])
            self.assertIsNone(r["arithmetic_result"])
            s=scope(method,units=[("x","f0"),("y","f0")])
            self.assertEqual(evaluate(s,[])["status"],"blocked")
    def test_fpr_reference_all_patterns(self):
        for n in range(1,7):
            s=scope("fpr",n)
            for vals in product((False,True,None),repeat=n):
                r=evaluate(s,[("u"+str(i),v) for i,v in enumerate(vals)])
                a=r["arithmetic_result"]; x=vals.count(True); u=vals.count(None)
                self.assertEqual(a["possible_counts"],(x,x+u))
                self.assertEqual(a["sensitivity"],fpr_missing_verdict_sensitivity(n,x,u,F(1,2)))
        s=scope("fpr")
        self.assertIsNone(evaluate(s,[("u0",False)])["arithmetic_result"])
        self.assertIsNone(evaluate(s,[("u"+str(i),False) for i in range(6)],finalized=False)["arithmetic_result"])
    def test_rank_reference_and_missing_not_early(self):
        for n in range(1,6):
            s=scope("rank",n)
            for vals in product((0,1,"early",None),repeat=n):
                r=evaluate(s,[("u"+str(i),v) for i,v in enumerate(vals)])
                if None in vals:
                    self.assertIsNone(r["arithmetic_result"])
                    self.assertEqual(r["status"],"unverified")
                else:
                    a=r["arithmetic_result"];k=marginal_rank(n,F(1,3))
                    self.assertEqual(a["threshold"],finite_threshold(vals,k,smoothed=True))
                    self.assertIsNone(a["conditional_risk_bound"])
                    self.assertEqual(a["status"],"blocked_rank" if a["threshold"] is None else "conditional_threshold")
    def test_scope_and_review_binding(self):
        s=scope("fpr");c=claims(s);o=[("u"+str(i),False) for i in range(6)]
        newer=freeze("fpr",s["units"],s["nodes"],s["edges"],{"cap":"2/3","tail":"1/20"})
        for x,h,review in [(newer,digest(s),c),(newer,digest(newer),c),(s,digest(s),{})]:
            with self.assertRaises(ValueError): assess(x,h,o,review,finalized=True)
        for state,basis in [(1,BASIS),(0,BASIS),(True,None),(None,BASIS),(False,"not-hash")]:
            with self.assertRaises(ValueError):review_claim(s,state,basis)
        swapped=scope("rank")
        with self.assertRaises(ValueError):assess(swapped,digest(swapped),[],c,finalized=True)
    def test_invalid_inputs_not_silently_counted(self):
        for method in REQUIRED:
            s=scope(method)
            for o in [[("u0",None),("u0",None)],[("stranger",None)],[("u0",0.0)]]:
                with self.assertRaises(ValueError): evaluate(s,o)
        with self.assertRaises(ValueError): evaluate(scope("fpr"),[("u0",1)])
        with self.assertRaises(ValueError): evaluate(scope("rank"),[("u0",True)])
        with self.assertRaises(ValueError): evaluate(scope("rank"),[("u0","unknown")])
        with self.assertRaises(ValueError): scope("fpr",units=[("u","f0"),("u","f1")])
        with self.assertRaises(ValueError): scope("fpr",units=[("u","missing")])
        with self.assertRaises(ValueError): scope("fpr",edges=[("f0","f1"),("f1","f0")])

if __name__=="__main__":
    unittest.main()
