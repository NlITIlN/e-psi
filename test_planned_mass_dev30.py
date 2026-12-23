import unittest
from fractions import Fraction as F
from planned_mass_dev30 import Item,Observation,resolve,joint_plus_minus,checks
class PlannedMassDev30(unittest.TestCase):
    def test_duplicates_and_distinct_claims(self):
        plan=[Item("a","same","claim1",F(2)),Item("b","same","claim2",F(1))]
        e=Observation("a","same","e1","plus");r=resolve(plan,[e,e,Observation("a","same","e2","plus")])
        self.assertEqual(r["masses"]["plus"],F(2,3));self.assertEqual(r["masses"]["unknown"],F(1,3))
        self.assertEqual(r["unique_observations"],2)
        with self.assertRaises(ValueError):resolve(plan+[Item("c","same","claim1",F(9))],[])
        with self.assertRaises(ValueError):resolve(plan,[Observation("a","wrong","e","plus")])
        with self.assertRaises(ValueError):resolve(plan,[e,Observation("a","same","e1","minus")])
    def test_conflict_not_majority_and_critical(self):
        p=[Item("a","x","claim",F(1),True)]
        r=resolve(p,[Observation("a","x",str(i),"plus") for i in range(9)]+[Observation("a","x","z","minus")])
        self.assertEqual(r["masses"]["unknown"],F(1));self.assertEqual(r["critical"]["unknown"],["a"])
        self.assertEqual(r["reasons"]["a"],"conflicting_observations")
        self.assertIsNone(resolve([],[]))
    def test_exact_joint(self):
        r=checks();self.assertEqual((r["rosters"],r["assignments"]),(3615,14424))
        self.assertFalse(r["example_both_maximum_feasible"]);self.assertEqual(r["critical_unknown"],["c"])
