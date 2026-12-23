import unittest
from fractions import Fraction as F
from displayed_rates_dev31 import checks,annual,nearest_cell,intersect
class DisplayedRatesDev31(unittest.TestCase):
    def test_exact_conditional_cells(self):
        r=checks();self.assertEqual(r["average_overlap_half_open"],["69/20","7/2"])
        self.assertEqual(r["relative_revision_percent_open"],["0","80/9"])
        self.assertTrue(r["quarter_display_0_6_consistent_for_all_annual_cell"])
    def test_adjacent_halves_do_not_intersect(self):
        self.assertIsNone(intersect(nearest_cell(F("2.3")),nearest_cell(F("2.4"))))
        self.assertNotEqual(annual(F("0.6")),F("2.4"))
    def test_invalid_rate_and_grid(self):
        for x in (F("2.31"),F("-1"),2.4):
            with self.assertRaises(ValueError):nearest_cell(x)
