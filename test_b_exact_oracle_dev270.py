import unittest,json
from fractions import Fraction as F
from itertools import product
import b_exact_oracle_dev270 as b

class TestDev270(unittest.TestCase):
    def assertBoth(self,p):
        self.assertEqual(b.rational_oracle(p),b.enumeration_oracle(p))
    def test_receipt_replay(self):
        r=json.loads(b.RECEIPT.read_bytes());self.assertEqual(r,b.build());self.assertEqual(r["count"],12);self.assertEqual(r["model_calls"],0)
    def test_all_author_keys(self):
        _,ref=b.load_cases()
        for r in ref:
            a=tuple(F(v) for v in r["author_expected"])
            self.assertEqual(a,b.rational_oracle(r["parameters"]))
            self.assertEqual(a,b.enumeration_oracle(r["parameters"]))
    def test_conditional_exhaustive(self):
        n=0;empty=0
        for cells in product(range(4),repeat=4):
            for condition,target in product(("marked","first_group","second_group"),("orange","marked")):
                p=dict(kind="conditional",cells=list(cells),condition=condition,target=target)
                denom=dict(marked=cells[0]+cells[2],first_group=cells[0]+cells[1],second_group=cells[2]+cells[3])[condition]
                if not denom:
                    with self.assertRaises(ValueError):b.rational_oracle(p)
                    with self.assertRaises(ValueError):b.enumeration_oracle(p)
                    empty+=1
                else:self.assertBoth(p);n+=1
        self.assertEqual(n,1440);self.assertEqual(empty,96)
    def test_draw_exhaustive(self):
        n=0
        for total in range(1,16):
            for marked in range(total+1):
                for replacement in (True,False):
                    if total==1 and not replacement:continue
                    self.assertBoth(dict(kind="draw",total=total,marked=marked,replacement=replacement));n+=1
        self.assertEqual(n,268)
    def test_union_exhaustive(self):
        n=0
        for an,bn in product(range(1,9),repeat=2):
            for a,x in product(range(an+1),range(bn+1)):
                self.assertBoth(dict(kind="union",a=[a,an],b=[x,bn]));n+=1
        self.assertEqual(n,1936)
    def test_missing_exhaustive(self):
        n=0
        for x,y,u in product(range(5),range(5),range(9)):
            if x+y+u==0:continue
            self.assertBoth(dict(kind="missing",positive=x,negative=y,unknown=u));n+=1
        self.assertEqual(n,224)
    def test_rounding_exhaustive(self):
        n=0
        for step,k in product(range(1,21),range(11)):
            self.assertBoth(dict(kind="rounding",display=step*k,step=step));n+=1
        self.assertEqual(n,220)
    def test_invalid_oracle_inputs(self):
        bad=[dict(kind="conditional",cells=[0,1,0,1],condition="marked",target="orange"),
             dict(kind="draw",total=1,marked=1,replacement=False),
             dict(kind="draw",total=4,marked=5,replacement=True),
             dict(kind="union",a=[1,0],b=[1,2]),
             dict(kind="union",a=[True,2],b=[1,2]),
             dict(kind="missing",positive=0,negative=0,unknown=0),
             dict(kind="rounding",display=7,step=10),
             dict(kind="rounding",display=-10,step=10),
             dict(kind="rounding",display=0,step=0)]
        for p in bad:
            for fn in (b.rational_oracle,b.enumeration_oracle):
                with self.assertRaises(ValueError):fn(p)
    def test_exact_equivalents(self):
        for raw in ('{"value":"1/2"}','{"value":"2/4"}','{"value":"0.5"}',' {"value":"+0.50"} '):
            r=b.evaluate(raw,"scalar",[F(1,2)]);self.assertTrue(r["technical_valid"] and r["semantic_exact"])
    def test_approximation_not_exact(self):
        r=b.evaluate('{"value":"0.3333333333"}',"scalar",[F(1,3)]);self.assertTrue(r["technical_valid"]);self.assertFalse(r["semantic_exact"])
    def test_technical_failures(self):
        for raw in ('{"value":0.5}','{"value":true}','{"value":"1/0"}','{"value":"NaN"}','{"value":NaN}','{"value":"1e-1"}','{"value":"1/2","extra":0}','{"value":"1/2","value":"1/2"}','```json\n{"value":"1/2"}\n```','{"min":"1","max":"2"}','[]','"1/2"',''):
            r=b.evaluate(raw,"scalar",[F(1,2)]);self.assertTrue(r["received"]);self.assertFalse(r["technical_valid"]);self.assertIsNone(r["semantic_exact"])
    def test_missing_not_error_or_zero(self):
        r=b.evaluate(None,"scalar",[F(0)]);self.assertFalse(r["received"]);self.assertFalse(r["technical_valid"]);self.assertIsNone(r["semantic_exact"])
    def test_negative_semantic_controls(self):
        _,ref=b.load_cases();keys={r["id"]:r for r in ref}
        wrong={"B270-01":'{"value":"9/60"}',"B270-05":'{"value":"49/121"}',"B270-06":'{"value":"6/56"}',"B270-07":'{"min":"6/21","max":"14/29"}',"B270-08":'{"min":"0","max":"0"}',"B270-10":'{"min":"735","max":"745"}',"B270-11":'{"min":"-5","max":"4"}'}
        for i,raw in wrong.items():
            r=keys[i];z=b.evaluate(raw,r["response_kind"],tuple(F(v) for v in r["author_expected"]));self.assertTrue(z["technical_valid"]);self.assertFalse(z["semantic_exact"])
    def test_reversed_range_semantic_wrong(self):
        z=b.evaluate('{"max":"0","min":"4/17"}',"range",[F(0),F(4,17)]);self.assertTrue(z["technical_valid"]);self.assertFalse(z["semantic_exact"])
    def test_range_equivalent(self):
        z=b.evaluate('{"max":"0.625","min":"10/24"}',"range",[F(5,12),F(5,8)]);self.assertTrue(z["technical_valid"] and z["semantic_exact"])
