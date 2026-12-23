import json
import unittest
from c45_scope_atomic_plan import *
from c45_scope_atomic_receipt import valid,evaluate

class C45PlanTest(unittest.TestCase):
    def setUp(self):
        self.p,self.k,self.maps,self.m=load()
    def rows(self,p='qwen'):
        return strict_json(self.p[p].split('ITEMS:\n',1)[1].encode())
    def row(self,cid,p='qwen'):
        i=next(i for i,c in self.maps[p].items() if c==cid)
        r=next(r for r in self.rows(p) if r['item_id']==i)
        k=next(k for k in self.k[p] if k['item_id']==i)
        return r,k
    def encoded(self,rows):return '\n'.join(json.dumps(x) for x in rows)
    def test_plan_and_blinding(self):
        self.assertTrue(validate(self.p,self.k,self.maps,self.m))
        for p in PROVIDERS:
            self.assertEqual(len({x['fact_id'] for x in self.rows(p)}),2)
            self.assertNotIn('additional_unsupported":',self.p[p].split('ITEMS:\n',1)[1])
    def test_all_author_keys_valid(self):
        for p in PROVIDERS:
            for r,k in zip(self.rows(p),self.k[p]):
                self.assertIsNone(valid(k,r))
    def test_mismatch_and_duplicate_rejected(self):
        r,k=self.row('lamp_full');wrong=dict(k,item_id=k['fact_id'])
        self.assertEqual(valid(wrong,r),'binding')
        d=evaluate({'qwen':self.encoded([wrong,*self.k['qwen'][:4],self.k['qwen'][0]])})
        self.assertEqual(d['groups']['qwen']['counts']['duplicate'],1)
        self.assertEqual(d['qualifying_votes'],3)
        self.assertEqual(d['planned_votes'],36)
    def test_partial_and_denial_distinct(self):
        _,a=self.row('lamp_partial');_,b=self.row('lamp_denial')
        self.assertEqual((a['coverage'],a['truth'],a['components']['total']),('P','S','M'))
        self.assertEqual((b['coverage'],b['truth'],b['components']['number']),('P','C','W'))
    def test_percentage_not_counts(self):
        _,k=self.row('lamp_percent');self.assertEqual(k['components'],{'number':'M','total':'M','condition':'Y'})
    def test_wrong_scope_and_addition(self):
        _,k=self.row('tank_chamber_scope');self.assertEqual((k['truth'],k['components']['number'],k['components']['scope'],k['additional_unsupported']),('U','Y','W','N'))
        _,k=self.row('tank_extra');self.assertEqual((k['truth'],k['additional_unsupported']),('S','Y'))
    def test_key_receipt_and_missing_provider(self):
        d=evaluate({x:self.encoded(self.k[x]) for x in ('qwen','deepseek')})
        self.assertEqual(d['qualifying_votes'],24)
        self.assertEqual(d['pairs']['qwen:deepseek']['exact_fields_agree'],12)
        self.assertEqual(d['pairs']['qwen:studio']['comparable'],0)
        self.assertEqual(d['groups']['studio']['counts']['missing'],12)
    def test_nonliteral_not_valid(self):
        r,k=self.row('tank_full');self.assertEqual(valid(dict(k,quote='12 litres total'),r),'P_contract_or_nonliteral')
    def test_missing_coverage_contract(self):
        r,k=self.row('tank_missing');self.assertEqual(valid(dict(k,truth='S'),r),'M_contract')