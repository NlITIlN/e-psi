import json
import unittest
from pathlib import Path
from a_qualifier_reference import exact_span_status
ROOT=Path(__file__).parent

class TestATransferReceipt(unittest.TestCase):
    def setUp(self):
        self.src=json.loads((ROOT/"evidence/v36_a_public_transfer_2026-12-22.json").read_bytes())
        self.receipt=json.loads((ROOT/"evidence/v36_a_transfer_annotation_partial_2026-12-22.json").read_bytes())
        self.rows={(r["directory"],x["dispatch_id"]):x for r in self.src["runs"] for x in r["rows"]}
    def paired(self,provider):
        return {self.src["private_dispatch_manifest"][provider][x["blind_id"]]["dispatch_id"]:x for x in self.receipt["providers"][provider]["rows"]}
    def test_paired_agreement_except_qualifier_vocabulary(self):
        q=self.paired("qwen");d=self.paired("deepseek")
        self.assertEqual(set(q),set(d))
        self.assertEqual(len(q),8)
        differences=[]
        for i in q:
            self.assertEqual(q[i]["key"],d[i]["key"])
            self.assertEqual({k:v["state"] for k,v in q[i]["slots"].items()},{k:v["state"] for k,v in d[i]["slots"].items()})
            if q[i]["qualifier_reported"]!=d[i]["qualifier_reported"]:
                differences.append((q[i]["blind_id"],q[i]["qualifier_reported"],d[i]["qualifier_reported"]))
        self.assertEqual(differences,[("A8105CA9D3",["preserved","not_applicable","preserved"],["preserved","missing","preserved"])])
    def test_exact_slot_spans_and_reported_offsets(self):
        for provider in ("qwen","deepseek"):
            count=0
            for record in self.receipt["providers"][provider]["rows"]:
                m=self.src["private_dispatch_manifest"][provider][record["blind_id"]]
                txt=self.rows[(m["run"],m["dispatch_id"])]["answer_body"].strip()
                for val in record["slots"].values():
                    if val["state"]=="missing":
                        self.assertIsNone(val["span"]);continue
                    self.assertEqual(exact_span_status(txt,val["span"]),"exact")
                    if "reported_offsets" in val:
                        self.assertEqual(exact_span_status(txt,val["span"],*val["reported_offsets"]),"exact")
                    count+=1
            self.assertEqual(count,21)
    def test_missing_studio_not_an_agreement_vote(self):
        self.assertEqual(self.receipt["providers"]["gemini_studio"]["status"],"submitted_then_browser_reset_not_recovered")
        self.assertNotIn("rows",self.receipt["providers"]["gemini_studio"])
        self.assertFalse(self.receipt["human_ground_truth"])

