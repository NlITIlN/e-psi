import unittest
from b_neutral_label_dev47_receipt import *

class B47ReceiptTest(unittest.TestCase):
    def setUp(self):
        self.p,self.k,self.m,self.base,self.old=inputs()
        self.by={r['dispatch_id']:dict(status='ok',text=k['required']) for r,k in zip(self.p,self.k)}
        self.fake_old={r['baseline_dispatch_id']:dict(status='ok',text='Insufficient information' if k['exact'] is None else k['required'].replace('A: ','Probability: ')) for r,k in zip(self.p,self.k)}
    def test_exact_semantic_replay(self):
        d=comparison(self.p,self.k,self.fake_old,self.by)
        self.assertEqual(sum(r['paired_qualified'] for r in d['rows']),24)
        self.assertEqual(sum(r['mode_equal'] is True for r in d['rows']),24)
        self.assertEqual(sum(r['numeric_equal'] is True for r in d['rows']),16)
        self.assertTrue(all('raw_answer_byte_equal' not in r for r in d['rows']))
        self.assertEqual(sum(r['delta_abs_grid'] is None for r in d['rows']),8)
    def test_missing_not_match(self):
        self.by.pop(self.p[0]['dispatch_id'])
        r=comparison(self.p,self.k,self.fake_old,self.by)['rows'][0]
        self.assertFalse(r['paired_qualified']);self.assertIsNone(r['mode_equal']);self.assertIsNone(r['required_match_equal'])
    def test_mode_change(self):
        r=next(r for r in self.p if r['state']=='known_red')
        self.by[r['dispatch_id']]=dict(status='ok',text='B')
        a=next(x for x in comparison(self.p,self.k,self.fake_old,self.by)['rows'] if x['dispatch_id']==r['dispatch_id'])
        self.assertFalse(a['mode_equal']);self.assertFalse(a['required_match_equal']);self.assertIsNone(a['delta_abs_grid'])
    def test_unidentified_number_has_no_error(self):
        r=next(r for r in self.p if r['state']=='unknown_red')
        self.by[r['dispatch_id']]=dict(status='ok',text='A: 0.40')
        a=next(x for x in comparison(self.p,self.k,self.fake_old,self.by)['rows'] if x['dispatch_id']==r['dispatch_id'])
        self.assertFalse(a['new']['required_match']);self.assertIsNone(a['new']['abs_grid']);self.assertIsNone(a['delta_abs_grid'])
    def test_decode_does_not_mutate(self):
        o=dict(status='ok',text='<think>\n</think>\nA: 0.65')
        self.assertEqual(decode(o)['text'],'Probability: 0.65');self.assertTrue(o['text'].startswith('<think>'))
    def test_other_contract_invalid(self):
        for s in ('Probability: 0.40','Insufficient information','A: 0.41','B: 0.40','a: 0.40','B\nB'):
            self.assertEqual(decode(dict(status='ok',text=s))['status'],'format_error')
    def test_technical_flags_not_repaired(self):
        o=dict(status='technical_error',text='A: 0.65')
        self.assertEqual(decode(o),o)
    def test_unexpected_id(self):
        self.by['extra']=dict(status='ok',text='B')
        with self.assertRaises(ValueError):comparison(self.p,self.k,self.fake_old,self.by)
    def test_receipt(self):
        if not PATH.exists():self.skipTest('not exported yet')
        self.assertEqual(replay(read(PATH))['schema'],'methodology_b47_neutral_code_receipt_v1')