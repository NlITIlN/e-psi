from fractions import Fraction as F
import unittest,itertools
from b_partial_control_dev08 import completion_bounds
from b_joint_control_count_dev06 import pair_control_m
from b_rounding_attainment_dev03 import cell,odds

GRID=tuple(F(i,20) for i in range(1,20))
class CompletionBoundsTests(unittest.TestCase):
    def test_full_parity(self):
        for a,b,c in itertools.product((F(1,10),F(1,2),F(9,10)),repeat=3):
            controls={"C1":c,"C2":F(1,2),"C3":c}
            r=completion_bounds(a,b,controls,2,F(1,3))
            self.assertEqual(r["fixed_roster_actual_joint"],pair_control_m(a,b,controls,2,F(1,3))["joint_control_relative"])
    def test_bruteforce_one_missing(self):
        for a,b,c in itertools.product((F(1,20),F(3,20),F(1,2),F(9,10)),repeat=3):
            controls={"C1":c,"C2":None}
            r=completion_bounds(a,b,controls,2,F(1,3))
            possible=any(pair_control_m(a,b,{"C1":c,"C2":x},2,F(1,3))["joint_control_relative"] for x in GRID)
            self.assertEqual(r["hypothetical_valid_completion_possible"],possible)
            self.assertIsNone(r["fixed_roster_actual_joint"])
    def test_two_missing_enumeration(self):
        for a,b in [(F(1,2),F(1,2)),(F(9,10),F(1,10)),(F(1,20),F(1,20))]:
            r=completion_bounds(a,b,{"C1":None,"C2":None},2,F(1,3))
            possible=any(pair_control_m(a,b,{"C1":x,"C2":y},2,F(1,3))["joint_control_relative"] for x,y in itertools.product(GRID,repeat=2))
            self.assertEqual(r["hypothetical_valid_completion_possible"],possible)
    def test_pair_incompatible_even_with_arbitrary_reference(self):
        r=completion_bounds(F(13,20),F(13,20),{"C1":None,"C2":F(7,20),"C3":F(9,20)},2,F(3,4))
        self.assertFalse(r["unrestricted_shared_reference_possible"])
        self.assertFalse(r["hypothetical_valid_completion_possible"])
        self.assertIsNone(r["fixed_roster_actual_joint"])
    def test_known_other_controls_can_rule_out_missing_completion(self):
        # Both true cells .95 imply reference odds > 10; two .05 controls
        # and a hypothetical interior-grid control cannot achieve the needed mean.
        r=completion_bounds(F(19,20),F(19,20),{"C1":F(1,20),"C2":F(1,20),"C3":None},1,1)
        self.assertTrue(r["unrestricted_shared_reference_possible"])
        self.assertFalse(r["hypothetical_valid_completion_possible"])
    def test_positive_completion_does_not_impute_actual(self):
        r=completion_bounds(F(1,2),F(1,2),{"C1":None,"C2":F(1,2)},1,1)
        self.assertTrue(r["hypothetical_valid_completion_possible"])
        self.assertIsNone(r["fixed_roster_actual_joint"])
    def test_unknown_valid_interiors_exclude_tie_to_boundary(self):
        # q=.05 has exact cell lower endpoint .025 excluded; .025 rounds to 0.
        self.assertEqual(cell(F(1,20)),(F(1,40),F(3,40),False))
        self.assertEqual(cell(F(19,20)),(F(37,40),F(39,40),False))
        self.assertEqual(odds(F(1,40)),F(1,39))
        self.assertEqual(odds(F(39,40)),F(39))
    def test_invalid_is_not_silently_unknown(self):
        for bad in (F(21,50),0,1,0.5):
            with self.assertRaises((ValueError,TypeError)):
                completion_bounds(F(1,2),F(1,2),{"C1":bad},1,1)
    def test_pinned_observation_replay(self):
        from b_partial_control_replay_dev08 import build
        from b_runner_dev01 import BASE,sha,strict_json
        raw=(BASE/'evidence/v36_b_partial_control_dev08_2026-12-23.json').read_bytes()
        self.assertEqual(sha(raw),'d735eb124b094f136e24972571397716bad39275f252acc2648e354ed1a91c07')
        r=build()
        self.assertEqual(r,strict_json(raw))
        self.assertEqual(r['counts']['pair_impossible_under_any_common_reference'],4)
        self.assertEqual(r['counts']['actual_control_relative_calculable'],2)
        self.assertEqual([x['observed_controls']['C1']['value'] for x in r['blocks'] if not x['fixed_roster_actual_calculable']],['11/25','21/50'])
if __name__=="__main__":unittest.main()