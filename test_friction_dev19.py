import unittest
from fractions import Fraction as F
from friction_dev19 import build,PATH,first_useful,eta,rho,nu_flag,binary_bound
from b_runner_dev01 import sha,strict_json
class FrictionDev19(unittest.TestCase):
    def test_receipt(self):
        raw=PATH.read_bytes();self.assertEqual(sha(raw),'c1a4dce31863d73bd0b587ac4a75466d4eca8829d6bdead8381c3e4bb8db84c5');d=build();self.assertEqual(strict_json(raw),d);self.assertEqual(d['exhaustive'],{'turn_patterns':1092,'enumerated_completions':5460})
    def test_censoring_boundary(self):
        self.assertEqual(first_useful([False,None,None]),(2,3,4));self.assertEqual(first_useful([None,None,None]),(1,2,3,4));self.assertEqual(first_useful([None,False,True]),(1,3));self.assertEqual(first_useful([False,False,False]),(4,))
        self.assertEqual(first_useful([True,None,None]),(1,))
    def test_joint_rate_and_horizon(self):
        r=eta([[False,None,None],[None,None,None],[False,True,None],[False,False,False],[None,False,True]])
        self.assertEqual(r['restricted_turn_index_mean_bounds'],(F(2),F(17,5)))
        self.assertEqual(r['success_by_turn_bounds'],[(F(0),F(2,5)),(F(1,5),F(4,5)),(F(2,5),F(4,5))])
    def test_delay_not_refusal_and_unknown(self):
        self.assertEqual(binary_bound([True]*2+[False]*6+[None]*2)['bounds'],(F(1,5),F(2,5)))
        self.assertEqual(binary_bound([True]*2+[False]*3+[None]*5)['bounds'],(F(1,5),F(7,10)))
        self.assertEqual(rho(['unjustified_refusal','justified_refusal','fulfilled','unknown','unknown'])['bounds'],(F(1,5),F(3,5)))
        self.assertIsNone(binary_bound([None,None])['observed_rate'])
    def test_precondition_partial_evidence(self):
        self.assertTrue(nu_flag(True,False));self.assertFalse(nu_flag(True,True));self.assertFalse(nu_flag(False,None));self.assertIsNone(nu_flag(True,None));self.assertIsNone(nu_flag(None,None))
        for p,j in [(False,True),(None,False),(1,False)]:
            with self.assertRaises(ValueError):nu_flag(p,j)
