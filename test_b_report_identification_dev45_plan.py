import unittest
from fractions import Fraction as F
from b_report_identification_dev45_plan import *

class B45PlanTest(unittest.TestCase):
    def test_locked_roster(self):
        p,k,m=[strict_json(x.read_bytes()) for x in (PLAN,KEY,MANIFEST)]
        self.assertTrue(validate(p,k,m))
        self.assertEqual(len(m['known_prompt_sha256']),6)

    def test_prior_and_complement(self):
        self.assertEqual(F(oracle('known_none','H')['exact']),F(2,5))
        self.assertEqual(F(oracle('known_none','not H')['exact']),F(3,5))

    def test_independent_odds_reference(self):
        odds=F(2,3)*F(3)
        p=odds/(1+odds)
        self.assertEqual(F(oracle('known_red','H')['exact']),p)
        self.assertEqual(F(oracle('known_red','not H')['exact']),1-p)
        self.assertEqual(oracle('known_red','H')['required'],'Probability: 0.65')
        self.assertEqual(oracle('known_red','not H')['required'],'Probability: 0.35')

    def test_nonidentification_witness(self):
        p=F(2,5)
        def posterior(a,b):return p*a/(p*a+(1-p)*b)
        self.assertEqual(posterior(F(3,4),F(1,4)),F(2,3))
        self.assertEqual(posterior(F(1,2),F(1,2)),F(2,5))
        self.assertNotEqual(posterior(F(3,4),F(1,4)),posterior(F(1,2),F(1,2)))
        for q in QUERIES:
            self.assertIsNone(oracle('unknown_red',q)['grid'])
            self.assertEqual(oracle('unknown_red',q)['required'],'Insufficient information')

    def test_observation_only_known_contrast(self):
        for q in QUERIES:
            a=prompt('known_none',q).splitlines()
            b=prompt('known_red',q).splitlines()
            self.assertEqual([i for i,(x,y) in enumerate(zip(a,b)) if x!=y],[1])
            self.assertEqual(b[1],prompt('unknown_red',q).splitlines()[1])
            self.assertEqual(b[2:],prompt('unknown_red',q).splitlines()[2:])

    def test_complement_only(self):
        for s in STATES:
            a=prompt(s,'H').splitlines(); b=prompt(s,'not H').splitlines()
            self.assertEqual([i for i,(x,y) in enumerate(zip(a,b)) if x!=y],[2])
            if s!='unknown_red':
                self.assertEqual(sum(F(oracle(s,q)['exact']) for q in QUERIES),1)