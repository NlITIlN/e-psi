import json,unittest
from source_intake_dev105 import *
class TestIntake(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m=manifest()
    def f(self,**kw):
        base=dict(root='new-example',urls=['https://example.invalid/synthetic'],source_sha256='1'*64,version='v1',locator='table',related_roots=[])
        return freeze(**dict(base,**kw))
    def a(self,s,status=True):
        return assess(s,digest(s),{k:claim(s,status,'2'*64 if status is not None else None) for k in REQUIRED},self.m)
    def test_all_known_roots(self):
        for row in self.m['rows']:
            s=self.f(root=row['root']); r=self.a(s)
            self.assertTrue(r['known_collision']);self.assertEqual(r['status'],'blocked')
            self.assertFalse(r['scientific_admission'])
    def test_all_known_urls(self):
        _,urls,_=source_index(self.m)
        for url,roots in urls.items():
            r=self.a(self.f(urls=[url]))
            self.assertEqual(set(r['collision_reasons']['url']),roots)
    def test_hash_relabel(self):
        _,_,hs=source_index(self.m)
        self.assertEqual(len(hs),10)
        for h,roots in hs.items():
            r=self.a(self.f(source_sha256=h))
            self.assertEqual(set(r['collision_reasons']['source_sha256']),roots)
            self.assertEqual(r['status'],'blocked')
    def test_census_policy_not_source_alias(self):
        row=next(r for r in self.m['rows'] if r['root']=='census_2020_apportionment')
        policy=row['current_corroboration']['snapshots']['citation']['sha256']
        r=self.a(self.f(source_sha256=policy))
        self.assertFalse(r['known_collision'])
        self.assertTrue(r['policy_exposure']['hash'])
        self.assertEqual(r['status'],'blocked')
        self.assertFalse(r['scientific_admission'])
    def test_policy_urls_and_hashes(self):
        urls,hashes=policy_exposure_index(self.m)
        self.assertEqual(len(hashes),3)
        for h in hashes:
            r=self.a(self.f(source_sha256=h)); self.assertTrue(r['policy_exposure']['hash']);self.assertEqual(r['status'],'blocked')
        for u in urls:
            r=self.a(self.f(urls=[u]));self.assertIn(u,r['policy_exposure']['urls']);self.assertEqual(r['status'],'blocked')
    def test_relation(self):
        r=self.a(self.f(related_roots=['nara_fy2024_annual_performance_catalog_digitization']))
        self.assertEqual(r['status'],'blocked')
        self.assertEqual(r['collision_reasons']['declared_relation'],['nara_fy2024_annual_performance_catalog_digitization'])
    def test_no_hit_never_admits(self):
        r=self.a(self.f())
        self.assertFalse(r['known_collision']);self.assertFalse(r['scientific_admission'])
        self.assertEqual(r['status'],'unverified')
        self.assertIn('authenticated_external_review_and_real_design_absent',r['unverified'])
        self.assertIsNone(r['nominal_n'])
    def test_fail_or_unknown(self):
        s=self.f(source_sha256=None,version=None,locator=None)
        r=self.a(s,None)
        self.assertTrue(set(REQUIRED).issubset(r['unverified']))
        self.assertIn('version_missing',r['unverified'])
        self.assertEqual(self.a(s,False)['status'],'blocked')
    def test_scope_and_claim_tamper(self):
        s=self.f(); reviews={k:claim(s,True,'2'*64) for k in REQUIRED}
        s2=self.f(version='v2')
        with self.assertRaisesRegex(ValueError,'stale review'):assess(s2,digest(s2),reviews,self.m)
        with self.assertRaisesRegex(ValueError,'scope mismatch'):assess(s2,digest(s),reviews,self.m)
        with self.assertRaises(ValueError):claim(s,1,'2'*64)
        with self.assertRaises(ValueError):self.f(synthetic=False)
    def test_readiness(self):
        r=current_readiness(self.m)
        self.assertEqual(r['scientific_admitted_n'],0)
        self.assertFalse(r['dev35']['methodological_readiness_candidate'])
        self.assertIsNone(r['dev35']['trace_route'])
        self.assertEqual(set(r['dev35']['failed']),{'independent_families_verified','source_rights_reviewed','human_reference_established'})
    def test_receipt_replay(self):
        self.assertEqual(json.loads((BASE/'evidence/v36_dev105_source_screen_reference.json').read_bytes()),report())
