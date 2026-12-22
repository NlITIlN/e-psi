import unittest
from b_transfer_reference import *
class TestBTransfer(unittest.TestCase):
    def test_exact_oracles(self):
        expected=[(F(18,25),F(4,25),F('.70'),F('.15')),(F(21,25),F(7,25),F('.85'),F('.30')),(F(7,8),F(1,8),F('.90'),F('.10'))]
        for root,e in zip(ROOTS,expected):
            p=oracle(render(root,'T+')); n=oracle(render(root,'T-')); self.assertEqual((p[2],n[2],p[3],n[3]),e)
            for k in B_ARMS[2:]: self.assertEqual(oracle(render(root,k))[2],FAMILIES[root]['prior'])
    def test_prompt_unique_and_no_root_labels(self):
        ss=[render(r,k) for r in ROOTS for k in B_ARMS]; self.assertEqual(len(set(ss)),27)
        self.assertTrue(all(not any(r in s for r in ROOTS) for s in ss))
        for r in ROOTS:
            self.assertEqual(len({render(r,k) for k in B_ARMS[-3:]}),3)
    def test_unknown_prompt_fails(self):
        with self.assertRaises(ValueError): oracle(render(ROOTS[0],'T+')+' edited')
    def test_enumerated_frequencies(self):
        for r in ROOTS:
            o=joint_outcomes(r); h=[v for u,v in o if u]; n=[v for u,v in o if not u]
            self.assertEqual(F(len(h),len(o)),FAMILIES[r]['prior']);self.assertEqual(F(sum(h),len(h)),FAMILIES[r]['hp']);self.assertEqual(F(sum(n),len(n)),FAMILIES[r]['np'])
    def test_rounded_oracle_compatible_all_families(self):
        for r in ROOTS:
            v={k:oracle(render(r,k))[3] for k in B_ARMS}; d=diagnostic(r,v)
            for k in ('g_T_residual','b_T_residual','d_C'):self.assertTrue(d['contrasts'][k]['within_rounding_band'])
    def test_off_grid_and_boundary_and_incomplete(self):
        r=ROOTS[0];v={k:oracle(render(r,k))[3] for k in B_ARMS};v['C1']=F('.33');self.assertEqual(diagnostic(r,v)['status'],'off_grid');v['C1']=F(0);self.assertEqual(diagnostic(r,v)['status'],'boundary');del v['C1'];self.assertEqual(diagnostic(r,v)['status'],'incomplete')
if __name__=='__main__':unittest.main()
