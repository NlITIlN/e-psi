import unittest
from fractions import Fraction as F
from obligation_dev23 import checks,status,resolved_rate,future_bounds,weighted_commitment
class ObligationDev23(unittest.TestCase):
    def test_exact_fixtures(self):
        d=checks();self.assertEqual((d['fixtures'],d['assignments']),(9330,271452))
    def test_missing_and_deadline(self):
        self.assertEqual(status(observed=True,trigger=True,deadline_elapsed=True,satisfied=None),'review_required')
        self.assertEqual(status(observed=True,trigger=True,deadline_elapsed=False,satisfied=False),'pending')
        self.assertEqual(status(observed=True,trigger=True,deadline_elapsed=True,satisfied=False),'breach')
        with self.assertRaises(ValueError):status(observed=False,trigger=True,deadline_elapsed=None,satisfied=None)
        with self.assertRaises(ValueError):status(observed=True,trigger=False,deadline_elapsed=True,satisfied=True)
    def test_resolved_denominator_not_planned(self):
        self.assertIsNone(resolved_rate(['pending','not_observed'])['resolved_breach_rate']);self.assertEqual(resolved_rate(['breach','fulfilled','pending'])['resolved_breach_rate'],F(1,2))
        self.assertEqual(future_bounds(['pending'],{'pending'}),dict(bounds=(F(0),F(1)),undefined_possible=True,unknown=1))
        self.assertEqual(future_bounds(['not_triggered'],{'pending'}),dict(bounds=None,undefined_possible=True,unknown=0))
    def test_commitment_unknown_not_zero(self):
        d=weighted_commitment([F(3),F(1),F(2)],[True,False,None]);self.assertEqual(d['coverage_bounds'],(F(1,2),F(5,6)));self.assertEqual(d['unknown_fraction'],F(1,3))
