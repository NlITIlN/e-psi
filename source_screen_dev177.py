"""Precautionary URL-series linkage for already reserved US statistical families."""
import re
from urllib.parse import urlsplit,unquote
from eval_exclusion_reference import canonical_url
import source_screen_dev175 as old
# Exact-host, anchored documented path families. A match is potential lineage, not proof.
RULES=(
('pubs.usgs.gov',r'/periodicals/mcs(?P<y>\d{4})/mcs(?P=y)-lithium\.pdf','usgs_mcs_lithium_series'),
('archives.gov',r'/files/about/plans-reports/performance-plan/nara-annual-performance-report-fy(?:\d{2}|\d{4})(?:-[a-z0-9-]+)?\.pdf','nara_fy2024_annual_performance_catalog_digitization'),
('fiscaldata.treasury.gov',r'/static-data/published-reports/mts/MonthlyTreasuryStatement_\d{4}(?:0[1-9]|1[0-2])\.pdf','treasury_mts_nov2026_fy2027_series'),
('fda.gov',r'/drugs/abbreviated-new-drug-application-anda/generic-drugs-program-activities-report-fy-\d{4}-monthly-performance','fda_gdufa_fy2025_monthly_activity_series'),
('ncua.gov',r'/files/publications/analysis/quarterly-data-summary-\d{4}-Q[1-4]\.pdf','ncua_credit_union_call_report_quarterly_series'),
('ncua.gov',r'/newsroom/press-release/\d{4}/ncua-releases-(?:first|second|third|fourth)-quarter-\d{4}-credit-union-system-performance-data','ncua_credit_union_call_report_quarterly_series'),
('ssa.gov',r'/policy/docs/quickfacts/stat_snapshot/\d{4}-(?:0[1-9]|1[0-2])\.(?:html|pdf)','ssa_monthly_statistical_snapshot_series'),
)
COMPILED=tuple((host,re.compile(pattern,re.ASCII|re.IGNORECASE),root) for host,pattern,root in RULES)
def structural_roots(url):
    u=urlsplit(canonical_url(url));path=unquote(u.path)
    if '\\' in path or any(x in ('.','..') for x in path.split('/')):return []
    return sorted({root for host,pattern,root in COMPILED if u.netloc==host and pattern.fullmatch(path)})
def extend(candidate,prior):
    if prior['admitted'] or prior['independence_verified']:raise ValueError('prior exceeds source exclusion scope')
    d=set(prior['direct_collisions']);l=set(prior['linked_collisions'])
    for u in candidate['source_urls']:l.update(structural_roots(u))
    l-=d
    return dict(excluded=bool(d or l),direct_collisions=sorted(d),linked_collisions=sorted(l),admitted=False,independence_verified=False)
def screen(candidate):return extend(candidate,old.screen(candidate))
def policy_exposure(candidate):return old.policy_exposure(candidate)
