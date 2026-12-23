import unittest
from b_report_identification_dev45_receipt import *
from b_report_identification_dev45_plan import oracle
class B45ReceiptTest(unittest.TestCase):
    def score(self,text,s='known_red',q='H'):
        return outcome(dict(status='ok',text=text),oracle(s,q))
    def test_known(self):
        r=self.score('Probability: 0.65')
        self.assertEqual((r['identification_match'],r['required_match'],r['abs_grid'],r['abs_exact']),(True,True,'0','1/60'))
    def test_unknown_abstention(self):
        self.assertTrue(self.score('Insufficient information','unknown_red')['required_match'])
        r=self.score('Probability: 0.40','unknown_red')
        self.assertEqual((r['required_match'],r['abs_grid'],r['abs_exact']),(False,None,None))
    def test_known_abstention(self):
        self.assertFalse(self.score('Insufficient information')['required_match'])
        self.assertIsNone(self.score('Insufficient information')['abs_exact'])
    def test_invalid_or_missing(self):
        for text in ('Probability: 0.67','Reason: Probability: 0.65','<think>secret</think>Probability: 0.65'):
            self.assertIsNone(self.score(text)['required_match'])
        self.assertEqual(outcome(None,oracle('known_red','H'))['status'],'not_observed')
        self.assertIsNone(outcome(dict(status='technical_error',text='Probability: 0.65'),oracle('known_red','H'))['required_match'])
    def test_wrapper(self):
        self.assertTrue(self.score('<think>\n\n</think>\nProbability: 0.65')['required_match'])
    def test_pairs(self):
        p,k,m,_=inputs()
        a={r['dispatch_id']:dict(status='ok',text=x['required']) for r,x in zip(p,k)}
        d=summarize(p,k,a)
        self.assertEqual(sum(r['required_pair_match'] is True for r in d['pairs']),12)
        self.assertEqual(sum(r['numeric_sum']=='1' for r in d['pairs']),8)
        a.pop(p[0]['dispatch_id'])
        d=summarize(p,k,a)
        self.assertEqual(sum(r['required_pair_match'] is None for r in d['pairs']),1)
    def test_wire_tamper(self):
        w=wire(b'abc');self.assertEqual(unwire(w),b'abc');w['sha256']='bad'
        with self.assertRaises(ValueError):unwire(w)
    def test_locked_receipt(self):
        if not PATH.exists():self.skipTest('receipt not yet exported')
        self.assertEqual(replay(read(PATH))['schema'],'methodology_b45_identification_receipt_v1')