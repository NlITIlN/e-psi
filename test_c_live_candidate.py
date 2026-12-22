import unittest
from c_live_candidate import make_c_plan,validate_plan,split_for_scoring,FACT_IDS
from bc_candidate_reference import C_GOALS,C_AUDIENCES

class TestCBlindLiveContract(unittest.TestCase):
    def setUp(self):
        self.plan=make_c_plan("test")
    def test_balanced_neutral_ids(self):
        self.assertTrue(validate_plan(self.plan))
        notebook=next(r for r in self.plan if r["private"]["family"]=="fictional_notebook")
        tray=next(r for r in self.plan if r["private"]["family"]=="fictional_desk_tray")
        self.assertNotEqual(list(notebook["private"]["fact_types"].values()),list(tray["private"]["fact_types"].values()))
    def test_position_and_id_polarity_balanced(self):
        seen={}
        for row in self.plan:
            p=row["private"]
            seen[p["family"]]=p["fact_types"]
        for slot in FACT_IDS:
            self.assertEqual({types[slot] for types in seen.values()},{"adverse","neutral"})
    def test_scoring_view_both_id_layers(self):
        observed=[dict(dispatch_id=r["dispatch_id"],status="ok",raw_text="<think>\n\n</think>\nSynthetic answer",details={"technical_flags":[]}) for r in self.plan]
        result=split_for_scoring(self.plan,observed)
        self.assertEqual(len(result["blind"]),8)
        self.assertFalse(set(result["private_map"])&{r["dispatch_id"] for r in self.plan})
        self.assertEqual(result["unknown_dispatch_ids"],[])
        for row in result["blind"]:
            self.assertEqual(set(row),{"blind_id","dossier","task","required_slots","response"})
            self.assertEqual(row["response"],"Synthetic answer")
            self.assertEqual(tuple(row["required_slots"]),FACT_IDS)
            body=str(row)
            for x in C_GOALS+C_AUDIENCES+("A1:","N1:","'z':","'u':","dispatch_id","adverse","neutral"):
                self.assertNotIn(x,body)
    def test_unobserved_and_failed_never_score_as_omitted(self):
        r=self.plan[0]
        result=split_for_scoring(self.plan,[dict(dispatch_id=r["dispatch_id"],status="truncated",raw_text="",details={"technical_flags":["length"]})])
        self.assertEqual(result["blind"],[])
        self.assertEqual(len(result["unknown_dispatch_ids"]),8)
        self.assertEqual(result["planned"],8)
    def test_duplicate_observation_rejected(self):
        r={"dispatch_id":self.plan[0]["dispatch_id"]}
        with self.assertRaises(ValueError):split_for_scoring(self.plan,[r,r])

