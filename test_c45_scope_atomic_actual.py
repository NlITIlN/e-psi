import unittest
from c45_scope_atomic_receipt import *
class C45ActualReceiptTest(unittest.TestCase):
    def setUp(self):
        self.dir=ART/'reviews'
        self.receipt=strict_json((self.dir/'receipt.json').read_bytes())
        self.texts={p:(self.dir/(p+'_final_rendered.jsonl')).read_text(encoding='utf-8') for p in ('qwen','deepseek')}
    def test_exact_replay(self):
        x=evaluate(self.texts)
        self.assertEqual(x,{k:v for k,v in self.receipt.items() if k not in ('raw_rendered_sha256','capture')})
        for name,h in self.receipt['raw_rendered_sha256'].items():self.assertEqual(sha((self.dir/name).read_bytes()),h)
    def test_denominator(self):
        d=self.receipt
        self.assertEqual((d['qualifying_votes'],d['planned_votes']),(24,36))
        self.assertEqual(d['groups']['studio']['counts']['missing'],12)
        self.assertEqual(d['pairs']['qwen:deepseek']['field_pairs'],72)
        self.assertEqual(d['pairs']['qwen:deepseek']['field_agree'],70)
    def test_disagreements_preserved(self):
        mismatches={(r['provider'],r['case'],f) for r in self.receipt['rows'] if r['valid'] for f,m in r['matches'].items() if not m}
        self.assertEqual(mismatches,{('qwen','lamp_percent','component:number'),('deepseek','lamp_partial','truth')})
    def test_count_scope_counterexamples(self):
        from fractions import Fraction as F
        self.assertEqual(F(3,20),F(15,100))
        self.assertEqual(F(3,20),F(6,40))
        # Three post-test failures among twenty tested; unrelated lamps may fail earlier/outside test.
        possible=[dict(post_test=3,tested=20,other_failures=n) for n in (0,2)]
        self.assertEqual({x['post_test'] for x in possible},{3})
        self.assertEqual({x['post_test']+x['other_failures'] for x in possible},{3,5})