import unittest
from c_budget_sensitivity_dev15 import verify

class CBudgetSensitivityTests(unittest.TestCase):
    def test_exact_conditional_replay(self):
        d=verify()
        self.assertFalse(d["probabilities_inferred"])
        rows={(r["model"],r["mode"]):r for r in d["rows"]}
        a=rows["1.7b","unanimous_conservative"]
        self.assertEqual([x["assignment_count"] for x in a["budgets"]],[1,4,6,4,1])
        self.assertEqual([x["main_signs"] for x in a["budgets"]],[["+"]]*3+[["0"],["-"]])
        self.assertEqual([x["point_count"] for x in a["budgets"]],[1,2,3,2,1])
        b=rows["8b","unanimous_conservative"]
        self.assertEqual([x["point_count"] for x in b["budgets"]],[1,3,4,3,1])
        self.assertEqual(b["budgets"][2]["main_signs"],["+"])
        self.assertEqual(b["budgets"][2]["did_signs"],["+","-"])
        self.assertEqual(b["budgets"][1]["main_signs"],["+","0"])
        c=rows["8b","gemini_studio"]
        self.assertEqual([x["point_count"] for x in c["budgets"]],[1,2,1])
        self.assertEqual(c["budgets"][0]["points"],c["budgets"][2]["points"])
    def test_projection_and_count_denominators(self):
        d=verify()
        for r in d["rows"]:
            self.assertEqual(sum(b["assignment_count"] for b in r["budgets"]),2**r["unknown_slots"])
            pts={(x,y) for b in r["budgets"] for x,y,c in b["points"]}
            self.assertEqual(len(pts),r["projected_joint_points"])
            for b in r["budgets"]:
                self.assertEqual(sum(c for x,y,c in b["points"]),b["assignment_count"])
