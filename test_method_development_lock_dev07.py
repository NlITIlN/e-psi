import unittest,copy
from method_development_lock_dev07 import verify,guard_scientific_use
class DevelopmentLockTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.lock=verify()
    def test_inventory(self):
        d=self.lock
        self.assertEqual((d['artifact_count'],d['artifact_bytes'],d['root_count'],d['known_graph_component_count'],d['public_document_roots']),(387,6016420,43,42,18))
        self.assertEqual(len({r['path'] for r in d['artifacts']}),387)
        self.assertTrue(all(len(r['sha256'])==64 for r in d['artifacts']))
        self.assertFalse(d['independence_verified'])
    def test_lineage_and_rights(self):
        roots={r['root']:r for r in self.lock['roots']}
        self.assertEqual(roots['bls_atus_2025_cps_linked']['known_lineage_component'],roots['bls_april_2020_employment_snapshot']['known_lineage_component'])
        self.assertTrue(all(not r['scientific_admission'] and r['exclude_future_calibration_holdout'] for r in roots.values()))
        self.assertTrue(all(r['source_snapshot']=='summary_only_not_full_source_bytes' for r in roots.values() if r['kind']=='public_document'))
    def test_preserve_missing_quarantine(self):
        p=self.lock['historical_preservation']
        self.assertEqual((p['A004_original_unobserved'],p['A004_remaining_after_distinct_backfill']),(132,72))
        self.assertEqual(len(p['quarantined']),4);self.assertTrue(p['A004_wave1_unchanged'])
    def test_no_scientific_use_even_if_mutated(self):
        with self.assertRaises(ValueError):guard_scientific_use(self.lock)
        fake=copy.deepcopy(self.lock)
        for k in ('scientific_partition_frozen','scientific_acceptance','human_gold','historical_T01_T22_recovered','independence_verified'):fake[k]=True
        with self.assertRaises(ValueError):guard_scientific_use(fake)
if __name__=="__main__":unittest.main()
