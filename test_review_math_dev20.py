import unittest
from fractions import Fraction as F
from review_math_dev20 import build,PATH,options_checks,c_two,mcar,verify_reviewer_text
from b_runner_dev01 import sha,strict_json
from options_joint_dev18 import joint
from c_budget_sensitivity_dev15 import verify as c_verify
class ReviewMathDev20(unittest.TestCase):
    def test_receipt(self):
        raw=PATH.read_bytes();self.assertEqual(sha(raw),'62bbe9efad1968e08c72556480151e0e90a37b177bbbbb37abe8dbc1503a4bd1');self.assertEqual(strict_json(raw),build());self.assertEqual(len(verify_reviewer_text()),2)
    def test_deepseek_all_eight_points(self):
        actual=joint([frozenset({0,1}),frozenset({1}),frozenset(),None],3)
        rows=[('1/4 1/2 0','1/2','1/3 2/3 0'),('1/2 1/2 0','1/4','1/2 1/2 0'),('1/4 3/4 0','1/4','1/4 3/4 0'),('1/4 1/2 1/4','1/4','1/4 1/2 1/4'),('1/2 3/4 0','1/4','2/5 3/5 0'),('1/2 1/2 1/4','1/4','2/5 2/5 1/5'),('1/4 3/4 1/4','1/4','1/5 3/5 1/5'),('1/2 3/4 1/4','1/4','1/3 1/2 1/6')]
        expected={(tuple(map(F,a.split())),F(b),tuple(map(F,c.split()))) for a,b,c in rows}
        self.assertEqual(actual,expected)
    def test_studio_c_actual_receipt(self):
        r={(x['model'],x['mode']):x for x in c_verify()['rows']}
        a=r['1.7b','unanimous_conservative'];self.assertEqual(a['projected_joint_points'],9)
        self.assertEqual([x['main_range'] for x in a['budgets']],[[str(F(3,8)-F(k,8))]*2 for k in range(5)])
        self.assertEqual(a['budgets'][2]['points'],[['1/8','-1/4',1],['1/8','1/4',4],['1/8','3/4',1]])
        b=r['8b','unanimous_conservative'];self.assertEqual(b['budgets'][1]['points'][0],['0','0',1]);self.assertEqual(b['budgets'][2]['main_range'],['1/8','3/8']);self.assertEqual(b['budgets'][2]['did_range'],['-1/4','1/4'])
        s=r['8b','gemini_studio'];self.assertEqual(s['budgets'][0]['points'],s['budgets'][2]['points']);self.assertEqual(s['projected_joint_points'],3)
    def test_distinct_support_and_assignment_counts(self):
        r=c_two();self.assertEqual((r['unconstrained_multiplicity'],r['constrained_multiplicity']),(4,3))
        self.assertEqual(mcar()['conditional_k1_probabilities'],['81/82','1/82'])
        self.assertFalse(mcar()['mcar_sufficient_for_uniform'])
