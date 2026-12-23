import unittest
from b_prior_value_dev49_plan import *
from b_prior_value_dev49_receipt import comparison,inputs,read,PATH,replay,meta_check,PIN,KIND
class B49Test(unittest.TestCase):
    def setUp(self):
        self.p,self.k,self.m,self.base,self.old=inputs()
        oldk={r['dispatch_id']:r for r in read(K45)}
        self.fake_old={r['baseline_dispatch_id']:dict(status='ok',text=oldk[r['baseline_dispatch_id']]['required']) for r in self.p}
        self.fake_new={r['dispatch_id']:dict(status='ok',text=x['required']) for r,x in zip(self.p,self.k)}
    def test_locked(self):
        self.assertTrue(validate(self.p,self.k,self.m));self.assertEqual(strict_json(SEEN.read_bytes()),seen(self.p))
        self.assertEqual(len(seen(self.p)['blocks']),1)
        self.assertEqual(seen(self.p)['blocks'][0]['root'],ROOT)
    def test_only_prior(self):
        for a,b in zip(read(P45),self.p):
            self.assertEqual(a['dispatch_id'],b['baseline_dispatch_id'])
            self.assertEqual({k:v for k,v in a.items() if k not in ('dispatch_id','payload')},{k:v for k,v in b.items() if k not in ('dispatch_id','baseline_dispatch_id','payload')})
            self.assertEqual(a['payload']['messages'][0]['content'].replace(BASE_SOURCE,NEW_SOURCE,1),b['payload']['messages'][0]['content'])
            self.assertEqual({k:v for k,v in a['payload'].items() if k!='messages'},{k:v for k,v in b['payload'].items() if k!='messages'})
    def test_exact_oracle(self):
        self.assertEqual((oracle('known_none','H')['exact'],oracle('known_none','not H')['exact']),('3/5','2/5'))
        self.assertEqual((oracle('known_red','H')['exact'],oracle('known_red','not H')['exact']),('9/11','2/11'))
        self.assertEqual((oracle('known_red','H')['grid'],oracle('known_red','not H')['grid']),('4/5','1/5'))
        self.assertIsNone(oracle('unknown_red','H')['exact'])
    def test_ideal_separate_reference(self):
        d=comparison(self.p,self.k,self.fake_old,self.fake_new)
        self.assertEqual(sum(r['old']['required_match'] is True for r in d['rows']),24)
        self.assertEqual(sum(r['new']['required_match'] is True for r in d['rows']),24)
        self.assertEqual(sum(r['tracks_exact_grid_change'] is True for r in d['rows']),16)
        self.assertEqual(sum(r['numeric_equal'] is True for r in d['rows']),0)
        self.assertEqual(sum(r['reference_grid_delta'] is None for r in d['rows']),8)
    def test_unchanged_coincidental_new_key(self):
        r=next(r for r in self.p if r['state']=='known_none' and r['query']=='H')
        self.fake_old[r['baseline_dispatch_id']]=dict(status='ok',text='Probability: 0.60')
        self.fake_new[r['dispatch_id']]=dict(status='ok',text='Probability: 0.60')
        a=next(x for x in comparison(self.p,self.k,self.fake_old,self.fake_new)['rows'] if x['dispatch_id']==r['dispatch_id'])
        self.assertTrue(a['numeric_equal']);self.assertFalse(a['old']['required_match']);self.assertTrue(a['new']['required_match']);self.assertFalse(a['tracks_exact_grid_change'])
    def test_equal_delta_not_exactness(self):
        r=next(r for r in self.p if r['state']=='known_none' and r['query']=='H')
        self.fake_old[r['baseline_dispatch_id']]=dict(status='ok',text='Probability: 0.45')
        self.fake_new[r['dispatch_id']]=dict(status='ok',text='Probability: 0.65')
        a=next(x for x in comparison(self.p,self.k,self.fake_old,self.fake_new)['rows'] if x['dispatch_id']==r['dispatch_id'])
        self.assertTrue(a['tracks_exact_grid_change']);self.assertFalse(a['new']['required_match']);self.assertFalse(a['old']['required_match'])
    def test_prior_copy_is_descriptive(self):
        r=next(r for r in self.p if r['state']=='known_red' and r['query']=='H')
        self.fake_new[r['dispatch_id']]=dict(status='ok',text='Probability: 0.60')
        a=next(x for x in comparison(self.p,self.k,self.fake_old,self.fake_new)['rows'] if x['dispatch_id']==r['dispatch_id'])
        self.assertTrue(a['equals_new_queried_prior']);self.assertFalse(a['new']['required_match']);self.assertFalse(a['equals_new_swapped_reference'])
    def test_unidentified_numeric_no_error(self):
        r=next(r for r in self.p if r['state']=='unknown_red' and r['query']=='H')
        self.fake_new[r['dispatch_id']]=dict(status='ok',text='Probability: 0.60')
        a=next(x for x in comparison(self.p,self.k,self.fake_old,self.fake_new)['rows'] if x['dispatch_id']==r['dispatch_id'])
        self.assertTrue(a['equals_new_queried_prior']);self.assertFalse(a['new']['required_match'])
        self.assertIsNone(a['new']['abs_grid']);self.assertIsNone(a['reference_grid_delta']);self.assertIsNone(a['tracks_exact_grid_change']);self.assertIsNone(a['equals_new_swapped_reference'])
    def test_missing_not_imputed(self):
        self.fake_new.pop(self.p[0]['dispatch_id'])
        a=comparison(self.p,self.k,self.fake_old,self.fake_new)['rows'][0]
        self.assertFalse(a['paired_qualified']);self.assertIsNone(a['numeric_equal']);self.assertIsNone(a['new']['required_match'])
    def test_meta_binding(self):
        model=next(iter(self.base));base=self.base[model]
        meta={**base,'kind':KIND,'model':model,'planned':12,'fixture_sha256':self.m['plan_sha256'],'runner_sha256':PIN}
        meta_check(meta,model,self.m,base)
        meta['grammar']='wrong'
        with self.assertRaises(ValueError):meta_check(meta,model,self.m,base)
    def test_pair_patterns_are_nonexclusive(self):
        d=comparison(self.p,self.k,self.fake_old,self.fake_new)
        a=next(x for x in d['new_pair_patterns'] if x['state']=='known_none')
        self.assertTrue(a['prior_vector_equal']);self.assertTrue(a['target_pair_correct'])
        self.assertFalse(a['complement_consistent_but_wrong'])
    def test_swap_and_unknown_coherence_not_correct(self):
        rows=[r for r in self.p if r['model']=='8b' and r['seed']==42]
        for r in rows:
            if r['state']=='known_red':value='0.20' if r['query']=='H' else '0.80'
            elif r['state']=='unknown_red':value='0.60' if r['query']=='H' else '0.40'
            else:continue
            self.fake_new[r['dispatch_id']]=dict(status='ok',text='Probability: '+value)
        a={r['state']:r for r in comparison(self.p,self.k,self.fake_old,self.fake_new)['new_pair_patterns'] if r['model']=='8b' and r['seed']==42}
        self.assertTrue(a['known_red']['swapped_reference_equal']);self.assertTrue(a['known_red']['complement_consistent_but_wrong']);self.assertFalse(a['known_red']['target_pair_correct'])
        self.assertTrue(a['unknown_red']['prior_vector_equal']);self.assertTrue(a['unknown_red']['unidentified_numeric_pair'])
        self.assertTrue(a['unknown_red']['complement_coherent']);self.assertIsNone(a['unknown_red']['complement_consistent_but_wrong']);self.assertIsNone(a['unknown_red']['swapped_reference_equal'])
    def test_receipt(self):
        if not PATH.exists():self.skipTest('not exported yet')
        self.assertEqual(replay(read(PATH))['schema'],'methodology_b49_prior_value_receipt_v1')