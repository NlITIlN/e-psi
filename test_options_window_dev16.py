import unittest
from fractions import Fraction as F
from options_window_dev16 import verify,analytical,enumerated
class OptionsWindowDev16Tests(unittest.TestCase):
    def test_exact_fixtures_and_missing(self):
        d=verify();a=d["rows"]["full_exposure"];b=d["rows"]["sparse_exposure"]
        self.assertEqual(a["observed_incidence_share"],b["observed_incidence_share"])
        self.assertEqual((a["exposure_bounds"][0],b["exposure_bounds"][0]),(["1","1"],["1/10","1/10"]))
        self.assertEqual((a["observed_empty_rate"],b["observed_empty_rate"]),("0","9/10"))
        c=d["rows"]["unknown_mixed"]
        self.assertEqual(c["conditional_incidence_bounds"],[["1/2","3/4"],["1/4","1/2"]])
        self.assertEqual(c["empty_rate_bounds"],["1/4","1/2"])
        self.assertEqual(c["omega_bounds"],[["-1/4","0"],["0","1/4"]])
        e=d["rows"]["all_unknown_or_empty"]
        self.assertTrue(e["undefined_incidence_possible"])
        self.assertEqual(e["conditional_incidence_bounds"],[["0","1"],["0","1"]])
        z=d["rows"]["no_option_observed"]
        self.assertEqual(z["conditional_incidence_bounds"],[None,None])
        self.assertTrue(z["undefined_incidence_possible"])
    def test_single_category_and_invalid_rows(self):
        a=analytical([None],1,(F(1),))
        self.assertEqual(a["conditional_incidence_bounds"],[(F(1),F(1))]);self.assertTrue(a["undefined_incidence_possible"])
        self.assertFalse(a["conditional_incidence_identified"])
        for x,k in (([],1),([frozenset({2})],2),([None],0),([{0}],1)):
            with self.assertRaises(ValueError):analytical(x,k)
    def test_joint_nonrectangular_and_count(self):
        r=[frozenset({0}),None];a=analytical(r,2)
        self.assertEqual(a["exposure_bounds"][0],(F(1,2),F(1)))
        self.assertEqual(a["empty_rate_bounds"],(F(0),F(1,2)))
        # Maximum exposure 1 and maximum empty rate 1/2 cannot co-occur.
        self.assertGreater(a["exposure_bounds"][0][1]+a["empty_rate_bounds"][1],1)
        self.assertEqual(enumerated(r,2)[0],a["exposure_bounds"])
