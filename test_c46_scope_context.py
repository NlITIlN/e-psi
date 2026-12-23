import unittest
from c46_scope_context_plan import *
from c46_scope_context_receipt import evaluate as score
class C46PlanTest(unittest.TestCase):
    def setUp(self):
        self.p,self.k,self.maps,self.m=load()
    def test_locked(self):
        self.assertTrue(validate(self.p,self.k,self.maps,self.m))
        self.assertEqual(strict_json((ART/'seen_delta.json').read_bytes()),seen())
    def test_one_root(self):
        self.assertEqual(self.m['roots'],[ROOT]);self.assertEqual(len(strict_json((ART/'seen_delta.json').read_bytes())['blocks']),1)
    def test_context_and_open_closed_counterexample(self):
        rows={r[0]:r for r in CASES}
        a,b,c=(rows[x] for x in ('open_c_inherit','open_g_inherit','closed_g_inherit'))
        self.assertEqual(a[3],b[3]);self.assertEqual(b[3],c[3]);self.assertEqual((a[5],b[5],c[5]),('S','U','C'))
        self.assertEqual((a[8],b[8],c[8]),('Y','U','W'))
    def test_true_wrong_scope(self):
        r=next(r for r in CASES if r[0]=='open_g_override')
        self.assertEqual((r[5],r[6],r[7]),('S','C','W'))
    def test_ratio_missing(self):
        r=next(r for r in CASES if r[0]=='open_c_ratio')
        self.assertEqual((r[5],r[8],r[9]),('S','M','M'))
    def test_ideal_receipt_counts_agreement(self):
        s=score({p:'\n'.join(canonical(r).decode() for r in self.k[p]) for p in PROVIDERS[:2]})
        self.assertEqual(s['qualifying_votes'],24)
        self.assertEqual(s['pairs']['qwen:deepseek']['comparable'],12)
        self.assertEqual(s['pairs']['qwen:deepseek']['field_pairs'],84)
        self.assertEqual(s['pairs']['qwen:deepseek']['field_agree'],84)
        self.assertEqual(s['groups']['studio']['counts']['missing'],12)
    def test_disagree_not_missing(self):
        d={p:[dict(r) for r in self.k[p]] for p in PROVIDERS[:2]}
        row=next(r for r in d['qwen'] if self.maps['qwen'][r['item_id']]=='open_g_inherit')
        row['truth']='S'
        s=score({p:'\n'.join(canonical(r).decode() for r in votes) for p,votes in d.items()})
        self.assertEqual(s['qualifying_votes'],24)
        self.assertEqual(s['pairs']['qwen:deepseek']['field_pairs'],84)
        self.assertEqual(s['pairs']['qwen:deepseek']['field_agree'],83)
        self.assertEqual(s['pairs']['qwen:deepseek']['exact_fields_agree'],11)
    def test_wrong_binding_and_quote(self):
        d=[dict(r) for r in self.k['qwen']]
        r=next(r for r in d if r['coverage']=='P');r['quote']='not in answer'
        s=score({'qwen':'\n'.join(canonical(r).decode() for r in d)})
        self.assertEqual(s['qualifying_votes'],11)