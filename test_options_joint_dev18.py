import unittest
from fractions import Fraction as F
from options_joint_dev18 import build,PATH,vectors,witness,joint
from b_runner_dev01 import sha,strict_json
class OptionsJoint(unittest.TestCase):
    def test_receipt(self):
        b=PATH.read_bytes();self.assertEqual(sha(b),'4b1265058c00f074d13d7b028773974f9e9278debab57bcdd4369db5ba556266');d=strict_json(b);self.assertEqual(d,build());self.assertEqual((d['verified_vectors'],d['enumerated_assignments']),(612,5054));self.assertFalse(d['scientific_acceptance'])
    def test_constructive_sufficiency_and_rejections(self):
        self.assertEqual(witness(3,4,3,(2,2,1)),(frozenset({0,1}),frozenset({0,2}),frozenset({1}),frozenset()))
        self.assertEqual(witness(2,2,0,(0,0)),(frozenset(),frozenset()))
        for t,d in [(2,(0,1)),(1,(2,0)),(3,(1,1)),(0,(0,1))]:
            with self.assertRaises(ValueError):witness(2,2,t,d)
    def test_noncartesian_and_undefined(self):
        j=joint([frozenset({0}),None],2);self.assertEqual(len(j),4)
        self.assertNotIn(((F(1),F(0)),F(1,2),(F(1),F(0))),j)
        e=joint([frozenset(),None,None],2);self.assertIn(((F(0),F(0)),F(1),None),e)
        self.assertEqual(len(e),10)
    def test_closed_count_of_increment_vectors(self):
        from math import comb
        for k in range(1,7):
            for u in range(6):
                count=1+sum((t+1)**k-comb(t+k-1,k) for t in range(1,u+1))
                self.assertEqual(count,len(vectors(k,u)))
