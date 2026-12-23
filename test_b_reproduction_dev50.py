import copy, unittest
import b_reproduction_dev50_receipt as r
class ReproductionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m,cls.arms=r.inputs()
    def test_roster(self):
        self.assertEqual(len(self.arms),5)
        self.assertEqual(sum(len(x['rows']) for _,d,_,_,_ in self.arms.values() for x in d['runs']),120)
    def test_missing_not_imputed(self):
        d=r.replay(dict(manifest_sha256=r.MSHA,preflight=self.m['runtime'],runs=[]))
        self.assertEqual(len(d['rows']),120);self.assertEqual(len(d['pairs']),60)
        self.assertTrue(all(x['reproduced']['kind'] is None and x['raw_answer_byte_equal'] is None for x in d['rows']))
        self.assertEqual(sum(g['qualified'] for g in d['groups'].values()),0)
    def test_preflight_drift(self):
        x=copy.deepcopy(self.m['runtime']);x['binary_sha256']='bad'
        with self.assertRaises(ValueError):r.replay(dict(manifest_sha256=r.MSHA,preflight=x,runs=[]))
    def test_identity_across_all_originals(self):
        for stem,(mod,old,key,qrows,_) in self.arms.items():
            for run in old['runs']:
                for x in run['rows']:
                    q=qrows[x['dispatch_id']]
                    z=r.compare_row(stem,mod,q,key[x['dispatch_id']],x,x)
                    self.assertTrue(z['raw_answer_byte_equal'] and z['decoded_semantic_equal'] and z['strict_equal'])
    def test_raw_different_semantic_same(self):
        stem=r.STEMS[0];mod,old,key,qrows,_=self.arms[stem];x=old['runs'][0]['rows'][0];y=copy.deepcopy(x);y['parsed']['text']+=' '
        z=r.compare_row(stem,mod,qrows[x['dispatch_id']],key[x['dispatch_id']],x,y)
        self.assertFalse(z['raw_answer_byte_equal']);self.assertTrue(z['decoded_semantic_equal'])
    def test_unknown_numeric_not_accuracy(self):
        stem=r.STEMS[-1];mod,old,key,qrows,_=self.arms[stem]
        x=next(x for run in old['runs'] for x in run['rows'] if qrows[x['dispatch_id']]['state']=='unknown_red')
        y=copy.deepcopy(x);y['parsed']['text']='Probability: 0.60'
        z=r.compare_row(stem,mod,qrows[x['dispatch_id']],key[x['dispatch_id']],x,y)
        self.assertFalse(z['reproduced']['required_match']);self.assertIsNone(z['reproduced']['abs_grid'])
    @unittest.skipUnless(r.PATH.exists(),'actual B50 receipt not yet collected')
    def test_actual(self):
        d=r.read(r.PATH);s=r.replay(d)
        self.assertEqual(s,d['summary']);self.assertEqual(len(s['rows']),120)
        self.assertEqual(sum(g['planned'] for g in s['groups'].values()),120)
if __name__=='__main__':unittest.main()
