import copy,itertools,json,unittest
from collections import Counter
from math import comb
from fractions import Fraction as F
from pathlib import Path
from prospective_frame_draw_dev196 import draw_rank,freeze,fixture,replay,report,sha,unrank
D=Path(__file__).resolve().parent
class Dev196(unittest.TestCase):
    def test_combinadic_exhaustive(self):
        ncase=0
        for N in range(1,11):
            items=tuple(range(N))
            for k in range(N+1):
                ex=list(itertools.combinations(items,k));actual=[unrank(items,k,i) for i in range(comb(N,k))];self.assertEqual(ex,actual);ncase+=len(ex)
                for x in items:self.assertEqual(sum(x in s for s in actual),F(k,N)*len(ex))
        self.assertEqual(ncase,2046)
    def test_uniform_rank_exact_enumeration(self):
        for M in range(1,12):
            k=(M-1).bit_length();cnt=Counter()
            for v in range(2**(k*2)):
                b=format(v,f'0{k*2}b') if k else '';r=draw_rank(b,M,2);cnt[r['rank']]+=1
            self.assertEqual(len(set(cnt[i] for i in range(M))),1)
            self.assertEqual(F(cnt[None],2**(k*2)),F(2**k-M,2**k)**2)
        # Naive modulo biases when M=3, a two-bit word is equiprobable.
        self.assertEqual(Counter(x%3 for x in range(4)),Counter({0:2,1:1,2:1}))
    def test_joint_draws_prefix_independence_on_complete(self):
        counts=Counter()
        for v in range(256):
            b=f'{v:08b}';a=draw_rank(b,3,2)
            if a['rank'] is None:continue
            c=draw_rank(b[a['consumed']:],3,2)
            if c['rank'] is None:continue
            counts[(a['rank'],c['rank'])]+=1
        self.assertEqual(len(counts),9);self.assertEqual(len(set(counts.values())),1)
        self.assertEqual(sum(counts.values()),225)
    def test_frozen_frame_guard(self):
        fr=fixture();p=fr['payload'];self.assertEqual(freeze(list(reversed(p['rows'])),p['quotas']),fr)
        with self.assertRaises(ValueError):replay(fr,'000000','0'*64)
        changed=copy.deepcopy(fr);changed['payload']['max_attempts']=99
        with self.assertRaises(ValueError):replay(changed,'000000',fr['sha256'])
        for field,value in [('seen',True),('rights','unknown'),('provenance','unknown'),('reference_plan','unknown'),('component_id',p['rows'][1]['component_id']),('source_sha256',p['rows'][1]['source_sha256']),('disposition','excluded')]:
            rows=copy.deepcopy(p['rows']);rows[0][field]=value
            with self.assertRaises(ValueError,msg=field):freeze(rows,p['quotas'])
        rows=copy.deepcopy(p['rows']);rows[0]['outcome']=0
        with self.assertRaises(ValueError):freeze(rows,p['quotas'])
        with self.assertRaises(ValueError):freeze(p['rows'],{'fictional-alpha':2})
    def test_no_partial_sample(self):
        fr=fixture();a=replay(fr,'0000'+'11'*4,fr['sha256']);self.assertEqual(a['draws'][0]['status'],'selected');self.assertEqual(a['draws'][1]['status'],'rejection_cap');self.assertIsNone(a['selection']);self.assertEqual(a['status'],'incomplete_no_partial_sample')
        z=replay(fr,'0',fr['sha256']);self.assertIsNone(z['selection']);self.assertEqual(z['draws'][0]['status'],'entropy_exhausted')
    def test_receipt_scope(self):
        old=json.loads((D/'evidence/v37_dev196_fictional_frame_draw.json').read_text(encoding='utf-8'));self.assertEqual(report(),old)
        self.assertEqual(old['scientific_actual_n'],0)
        self.assertFalse(old['source_dispatch'])
        a=old['successful_example'];self.assertFalse(a['fair_independent_bits_verified']);self.assertFalse(a['scientific_admission']);self.assertFalse(a['actual_source_use']);self.assertEqual(len(a['selection']),4);self.assertEqual([x['conditional_inclusion_probability'] for x in a['draws']],['2/5','2/3']);self.assertFalse(a['model_training']);self.assertFalse(a['holdout_access']);self.assertFalse(a['calibration_access'])
if __name__=='__main__':unittest.main()
