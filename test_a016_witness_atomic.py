import unittest
from a016_witness_atomic_candidate import verify,screen_a016,ROOT,witness,CASES
from a016_witness_atomic_reference import analyze,valid
from b_runner_dev01 import canonical
class A016Witness(unittest.TestCase):
    def test_literal_independent_of_truth(self):
        d,p,m,s=verify();k=d['author_key']
        self.assertEqual(len(k),12)
        self.assertEqual((k['a']['sufficient'],k['b']['sufficient'],k['c']['sufficient']),('Y','N','Y'))
        self.assertEqual((k['c']['truth'],k['k']['truth']),('C','U'))
        self.assertEqual((k['d']['literal'],k['e']['unique']),('N','N'))
        self.assertEqual(k['f']['sufficient'],'N');self.assertEqual(k['g']['sufficient'],'N')
        self.assertEqual(s['known_roots'],51)
    def test_reference_not_imputation(self):
        d,p,_,_=verify();obs=[]
        for ident,case in p['qwen']['private_map'].items():
            obs.append(canonical({'id':ident,**d['author_key'][case]}).decode())
        r=analyze({'qwen':'\n'.join(obs)})
        self.assertEqual(r['per_provider']['qwen']['all_match'],12)
        self.assertEqual(r['per_provider']['studio']['qualified'],0)
        self.assertEqual(r['paired']['qwen:studio']['comparable'],0)
        r=analyze({'qwen':'\n'.join(obs+[obs[0]])})
        self.assertEqual(r['per_provider']['qwen']['qualified'],11)
    def test_screen(self):
        d,p,_,_=verify();c=dict(root='new_unknown',aliases=[],source_urls=[],source_text=d['rows'][0]['answer'],template_ids=['new_unknown'],template_skeleton='new skeleton',lineage_reviewed=True)
        self.assertIn(ROOT,screen_a016(c)['direct_collisions'])
    def test_bad_rows(self):
        self.assertFalse(valid(dict(id='i',coverage='M',truth='U',literal='Y',unique='Y',sufficient='N')))
        self.assertFalse(valid(dict(id='i',coverage='P',truth='C',literal='N',unique='NA',sufficient='Y')))