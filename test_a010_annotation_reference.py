import unittest,json
from a010_annotation_reference import *
class A010AnnotationTests(unittest.TestCase):
    def setUp(self):
        self.p={"rows":[{"id":"AAA","answer":"one value; another value; no result","slots":["value","result"]}]}
    def line(self,**changes):
        row={"id":"AAA","slot":1,"coverage":"P","truth":"S","quote":"one value","fidelity":"F"};row.update(changes);return json.dumps(row)
    def test_exact_quote(self):
        d,e=parse(self.line(),self.p);self.assertEqual(d["AAA",1]["quote_offset"],[0,9]);self.assertTrue(d["AAA",1]["contract_qualified"]);self.assertEqual(e,[])
    def test_quote_not_unique_and_not_found(self):
        for quote in ("value","One value"):
            d,e=parse(self.line(quote=quote),self.p);self.assertTrue(d["AAA",1]["structure_valid"]);self.assertFalse(d["AAA",1]["contract_qualified"])
    def test_null_and_truth_contract(self):
        d,e=parse(self.line(coverage="M",truth="NA",fidelity="NA",quote=None),self.p)
        self.assertTrue(d["AAA",1]["contract_qualified"])
        d,e=parse(self.line(coverage="M",truth="S",fidelity="NA",quote=None),self.p)
        self.assertFalse(d["AAA",1]["contract_qualified"])
    def test_duplicate_invalid_unknown(self):
        x=self.line()+"\n"+self.line()+"\n"+self.line(id="ZZZ")+"\n"+"{}"
        d,e=parse(x,self.p);self.assertFalse(d["AAA",1]["contract_qualified"]);self.assertEqual(len(e),3)
    def test_absence_not_agreement(self):
        d,b=load_frozen();r=analyze(d,b,{})
        self.assertEqual(r["planned"],96);self.assertEqual(len(r["rows"]),96);self.assertEqual(r["fully_qualified_slots"],0)
        self.assertEqual(r["unanimous_all_labels"],0);self.assertEqual(len(r["disagreements"]),32)
        self.assertTrue(all(v["planned"]==32 and v["observed"]==0 and v["numeric_planned"]==10 for v in r["per_provider"].values()))
if __name__=="__main__":unittest.main()
