import unittest
import public_source_registry_dev53 as r
from b_runner_dev01 import strict_json
class SourceRegistryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=r.build()
    def test_receipt(self):
        self.assertEqual(self.d,strict_json(r.PATH.read_bytes()))
    def test_counts(self):
        self.assertEqual(self.d['counts'],dict(roots=21,original_hash_rechecked=3,summary_only=18,review_before_additional_use=6,conditional_factual_summary=15,known_lineage_components=20,science_admitted=0))
    def test_local_original(self):
        self.assertTrue(r.verify_local_original())
    def test_no_admission(self):
        self.assertTrue(all(not x['scientific_admission'] and not x['human_reference'] and not x['legal_clearance'] and not x['independence_verified'] and x['exclude_future_calibration_holdout'] for x in self.d['rows']))
    def test_bls_lineage(self):
        a,b=[next(x for x in self.d['rows'] if x['root']==k) for k in ('bls_atus_2025_cps_linked','bls_april_2020_employment_snapshot')]
        self.assertEqual(a['known_lineage_component'],b['known_lineage_component'])
    def test_rights_distinction(self):
        u=next(x for x in self.d['rows'] if x['root']=='unesco_45com_inscriptions_2023')
        self.assertEqual(u['rights_status_at_prior_review'],'explicit_ai_training_restriction')
        self.assertEqual(u['future_use_disposition'],'permission_review_before_additional_use')
if __name__=='__main__':unittest.main()
