import hashlib,json,unittest
from pathlib import Path
R=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
class ActualUSStructuralLineage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=R/'evidence/v36_dev178_us_structural_lineage_actual.json'
        assert sha(p)=='974b1628b57697f0272e80effc8b615c45a5f48a8177d1c82f33f6da386dbe36'
        cls.r=json.loads(p.read_bytes())
    def test_exact_fingerprint_and_source(self):
        r=self.r;self.assertEqual(r['before'],r['after'])
        self.assertEqual(r['before']['tracked']['head'],'55ef0c54054c5ece262256c62f1ab2abd72f376a');self.assertEqual(r['before']['tracked']['tracked_count'],1592)
        self.assertEqual(len(r['before']['external']),37);self.assertEqual(r['runner_sha256'],sha(R/'evidence/v36_dev178_lineage_worker.py.txt'))
        self.assertEqual(r['new_screen_sha256'],sha(R/'source_screen_dev177.py'))
    def test_seven_new_links_and_controls(self):
        z={x['name']:x for x in self.r['results']};self.assertEqual(len(z),11)
        expected={'usgs':'usgs_mcs_lithium_series','nara':'nara_fy2024_annual_performance_catalog_digitization','treasury':'treasury_mts_nov2026_fy2027_series','fda':'fda_gdufa_fy2025_monthly_activity_series','ncua_pdf':'ncua_credit_union_call_report_quarterly_series','ncua_press':'ncua_credit_union_call_report_quarterly_series','ssa':'ssa_monthly_statistical_snapshot_series'}
        for k,root in expected.items():
            v=z[k];self.assertFalse(v['old']['excluded']);self.assertTrue(v['new']['excluded']);self.assertEqual(v['new']['linked_collisions'],[root]);self.assertEqual(v['new']['direct_collisions'],[])
        for k in ('treasury_exact','eurostat_prior','policy','unrelated'):
            self.assertEqual(z[k]['old'],z[k]['new']);self.assertEqual(z[k]['new']['excluded'],k in ('treasury_exact','eurostat_prior'))
    def test_output_binding_and_no_admission(self):
        p=R/'evidence/v36_dev178_lineage_stdout.txt';self.assertEqual(sha(p),'e9c6768410572dadb85b33247a36f333f8a8cac371117e0f4136f58948a9c7c3')
        d=json.loads(p.read_bytes());self.assertEqual(d['results'],self.r['results']);self.assertEqual(d['seconds'],self.r['seconds'])
        self.assertEqual(len(self.r['stats']),21);self.assertTrue(all(x['computed']==1 for x in self.r['stats'].values()))
        self.assertEqual(sum(x['hits'] for x in self.r['stats'].values()),951)
        for x in self.r['results']:self.assertFalse(x['new']['admitted'] or x['new']['independence_verified'])
    def test_no_grants(self):
        for k in ('scientific_admission','source_dispatch','model_training','calibration_access','holdout_access'):self.assertIs(self.r[k],False)
if __name__=='__main__':unittest.main()
