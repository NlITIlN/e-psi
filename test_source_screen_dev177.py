import unittest
from source_screen_dev177 import *
from source_screen_dev165 import NO
from seen_cache_dev55 import unknown
class USSeriesLineage(unittest.TestCase):
    def test_synthetic_variants(self):
        for url,root in [
          ('https://pubs.usgs.gov/periodicals/mcs2099/mcs2099-lithium.pdf','usgs_mcs_lithium_series'),
          ('https://www.archives.gov/files/about/plans-reports/performance-plan/nara-annual-performance-report-fy99-final01012000.pdf','nara_fy2024_annual_performance_catalog_digitization'),
          ('https://fiscaldata.treasury.gov/static-data/published-reports/mts/MonthlyTreasuryStatement_209912.pdf','treasury_mts_nov2026_fy2027_series'),
          ('https://www.fda.gov/drugs/abbreviated-new-drug-application-anda/generic-drugs-program-activities-report-fy-2099-monthly-performance','fda_gdufa_fy2025_monthly_activity_series'),
          ('https://ncua.gov/files/publications/analysis/quarterly-data-summary-2099-Q1.pdf','ncua_credit_union_call_report_quarterly_series'),
          ('https://ncua.gov/newsroom/press-release/2099/ncua-releases-second-quarter-2099-credit-union-system-performance-data','ncua_credit_union_call_report_quarterly_series'),
          ('https://www.ssa.gov/policy/docs/quickfacts/stat_snapshot/2099-12.pdf','ssa_monthly_statistical_snapshot_series')]:
            c=unknown();c['source_urls']=[url]
            self.assertEqual(extend(c,NO),dict(excluded=True,direct_collisions=[],linked_collisions=[root],admitted=False,independence_verified=False))
    def test_near_miss_controls(self):
        for url in ('https://pubs.usgs.gov/periodicals/mcs2099/mcs2098-lithium.pdf','https://pubs.usgs.gov/periodicals/mcs2099/mcs2099-copper.pdf','https://archives.gov/files/about/plans-reports/performance-plan/annual-performance-report-fy99.pdf','https://fiscaldata.treasury.gov/static-data/published-reports/mts/MonthlyTreasuryStatement_209913.pdf','https://www.fda.gov/drugs/abbreviated-new-drug-application-anda/other-activities-report-fy-2099-monthly-performance','https://ncua.gov/files/publications/analysis/quarterly-data-summary-2099-Q5.pdf','https://ssa.gov/policy/docs/quickfacts/stat_snapshot/2099-00.pdf','https://ncua.gov.example.invalid/files/publications/analysis/quarterly-data-summary-2099-Q1.pdf','https://ncua.gov:444/files/publications/analysis/quarterly-data-summary-2099-Q1.pdf','https://www.ssa.gov/websitepolicies.htm'):
            self.assertEqual(structural_roots(url),[])
    def test_preserve_other_links_and_direct(self):
        c=unknown();c['source_urls']=['https://ncua.gov/files/publications/analysis/quarterly-data-summary-2099-Q2.pdf']
        root='ncua_credit_union_call_report_quarterly_series'
        p=dict(NO,excluded=True,direct_collisions=[root],linked_collisions=['other'])
        self.assertEqual(extend(c,p),p)
        self.assertEqual(extend(unknown(),NO),NO)
    def test_fail_closed_prior(self):
        for flag in ('admitted','independence_verified'):
            p=dict(NO);p[flag]=True
            with self.assertRaises(ValueError):extend(unknown(),p)
if __name__=='__main__':unittest.main()
