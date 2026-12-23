import unittest
from b_grammar_order_dev46_receipt import *
class B46ReceiptTest(unittest.TestCase):
    def setUp(self):
        self.p,self.k,self.m,self.base,self.old=inputs()
        self.by={r['dispatch_id']:dict(status='ok',text=k['required']) for r,k in zip(self.p,self.k)}
        self.fake_old={r['baseline_dispatch_id']:dict(status='ok',text=k['required']) for r,k in zip(self.p,self.k)}
    def test_exact_replay(self):
        d=comparison(self.p,self.k,self.fake_old,self.by)
        self.assertEqual(sum(r['raw_answer_byte_equal'] is True for r in d['rows']),24)
        self.assertEqual(sum(r['numeric_equal'] is True for r in d['rows']),16)
        self.assertEqual(sum(r['delta_abs_grid'] is None for r in d['rows']),8)
    def test_missing_not_equal(self):
        self.by.pop(self.p[0]['dispatch_id'])
        d=comparison(self.p,self.k,self.fake_old,self.by)
        r=d['rows'][0]
        self.assertFalse(r['paired_qualified']);self.assertIsNone(r['raw_answer_byte_equal']);self.assertIsNone(r['mode_equal'])
    def test_abstain_mode_change(self):
        r=next(r for r in self.p if r['state']=='known_red')
        self.by[r['dispatch_id']]=dict(status='ok',text='Insufficient information')
        d=comparison(self.p,self.k,self.fake_old,self.by)
        a=next(x for x in d['rows'] if x['dispatch_id']==r['dispatch_id'])
        self.assertFalse(a['mode_equal']);self.assertFalse(a['required_match_equal']);self.assertIsNone(a['delta_abs_grid'])
    def test_mismatch_unknown_key_no_numeric_error(self):
        r=next(r for r in self.p if r['state']=='unknown_red')
        self.by[r['dispatch_id']]=dict(status='ok',text='Probability: 0.40')
        d=comparison(self.p,self.k,self.fake_old,self.by)
        a=next(x for x in d['rows'] if x['dispatch_id']==r['dispatch_id'])
        self.assertFalse(a['mode_equal']);self.assertFalse(a['required_match_equal']);self.assertIsNone(a['delta_abs_grid'])
    def test_wrappers_distinguish_raw_answer(self):
        r=self.p[0];self.by[r['dispatch_id']]['text']='<think>\n</think>\n'+self.by[r['dispatch_id']]['text']
        d=comparison(self.p,self.k,self.fake_old,self.by)
        self.assertFalse(d['rows'][0]['raw_answer_byte_equal']);self.assertTrue(d['rows'][0]['required_match_equal'])
    def test_unexpected_id(self):
        self.by['extra']=dict(status='ok',text='Insufficient information')
        with self.assertRaises(ValueError):comparison(self.p,self.k,self.fake_old,self.by)
    def test_receipt(self):
        if not PATH.exists():self.skipTest('not exported yet')
        self.assertEqual(replay(read(PATH))['schema'],'methodology_b46_grammar_order_receipt_v1')