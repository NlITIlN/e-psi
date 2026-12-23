import json
from pathlib import Path
import tempfile,unittest
from source_eligibility_manifest_dev104 import BASE,PINS,DOC_PINS,build,filename,load
class TestManifest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m=build(); cls.rows={x['root']:x for x in cls.m['rows']}
    def test_roster(self):
        c=self.m['counts']
        self.assertEqual((c['rows'],c['known_registered_roots'],c['linked_variants'],c['provisional_candidates'],c['known_components']),(26,24,1,1,23))
        self.assertEqual(len(self.rows),26)
    def test_restricted(self):
        rs=[r for r in self.rows.values() if r['eligibility_status']=='restricted_pending_specific_rights_determination']
        self.assertEqual(len(rs),6); self.assertEqual(len({r['known_component'] for r in rs}),6)
        self.assertTrue(all(r['policy_review'] and not r['legal_clearance'] for r in rs))
    def test_no_admission(self):
        for r in self.rows.values():
            self.assertTrue(r['seen'] and r['exclude_future_calibration_holdout'])
            self.assertFalse(any(r[k] for k in ('scientific_admission','independence_verified','legal_clearance','human_reference')))
            self.assertIsNone(r['independent_unit_id'])
        self.assertEqual(self.m['scientific_admitted_n'],0)
        self.assertIsNone(self.m['nominal_n']); self.assertIsNone(self.m['nominal_cp_bound'])
    def test_provenance_tiers(self):
        self.assertEqual(self.m['counts']['original_evidence'],{'captured_original_verified_in_prior_check':4,'historical_hash_record_only':4,'historical_summary_only':18})
        for r in self.rows.values():
            if r['original_evidence']=='historical_summary_only':self.assertEqual(r['original_records'],[])
            else:self.assertTrue(all(len(x['sha256'])==64 and x['bytes']>0 for x in r['original_records']))
        self.assertEqual(sum(len(r['original_records']) for r in self.rows.values() if r['original_evidence']=='captured_original_verified_in_prior_check'),5)
    def test_nara(self):
        r=self.rows['nara_fy2024_annual_performance_catalog_digitization']
        self.assertIsNone(r['known_component']); self.assertEqual(r['eligibility_status'],'provisional_screened_not_admitted')
        self.assertFalse(r['screen_status']['known_artifact_collision']); self.assertTrue(r['screen_status']['known_coverage_only'])
    def test_linked_eia(self):
        r=self.rows['eia_us_electricity_profile_2024_release_2025_11_10']
        self.assertEqual(r['known_component'],self.rows['eia_electricity_2023_feb2024']['known_component']); self.assertEqual(r['eligibility_status'],'linked_variant_excluded')
    def test_current_not_history(self):
        c=self.rows['census_2020_apportionment']; b=self.rows['bls_april_2020_employment_snapshot']
        self.assertEqual(c['original_evidence'],'historical_summary_only'); self.assertEqual(c['current_corroboration']['snapshots']['release']['bytes'],342696)
        self.assertFalse(c['current_corroboration']['historical_original_hash_available'])
        self.assertIsNone(b['current_corroboration']['original_sha256']); self.assertEqual(b['current_corroboration']['direct_http_status'],403)
        self.assertEqual(b['current_corroboration']['correction_dates'],['2020-05-11','2020-09-23'])
    def test_missing_is_explicit(self):
        for r in self.rows.values():
            for field in ('version','locator','upstream','source_type','unit_scope'):self.assertEqual(r[field] is None,field in r['unknown_fields'])
            self.assertTrue(all((BASE/p).is_file() for p in r['evidence_paths']))
    def test_tamper_fails(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)
            for k in PINS:
                dst=p/filename(k);dst.parent.mkdir(exist_ok=True);dst.write_bytes((BASE/filename(k)).read_bytes())
            for file in DOC_PINS:
                dst=p/file;dst.parent.mkdir(exist_ok=True);dst.write_bytes((BASE/file).read_bytes())
            dst=p/filename('v36_dev103_policy_recheck');dst.write_bytes(dst.read_bytes()+b' ')
            with self.assertRaisesRegex(ValueError,'pinned source changed'):load(p)
    def test_deterministic(self):
        self.assertEqual(build(),self.m)
        self.assertEqual(json.loads((BASE/'evidence/v36_dev104_source_eligibility_manifest.json').read_bytes()),self.m)
