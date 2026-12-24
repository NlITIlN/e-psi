"""Precautionary URL-series lineage extension; no claim that a new variant was accessed."""
import re
from urllib.parse import urlsplit,unquote
from eval_exclusion_reference import canonical_url
import source_screen_dev165 as old
DFT='uk_dft_gb_road_traffic_estimates_series'
EU='eurostat_env_wasmun_municipal_waste_series'
# Anchored path grammars restricted to official hosts. No arbitrary substring search.
DFT_ANNUAL=re.compile(r'/government/statistics/road-traffic-estimates-in-great-britain-\d{4}(?:/[^/]+)*\Z',re.ASCII)
DFT_PROVISIONAL=re.compile(r'/government/statistics/provisional-road-traffic-estimates-great-britain-[a-z]+-\d{4}-to-[a-z]+-\d{4}(?:/[^/]+)*\Z',re.ASCII)
EU_DATA=re.compile(r'/eurostat/databrowser/view/(?:env_wasmun|cei_pc031)(?:__custom_\d+)?(?:/default/table)?\Z',re.ASCII|re.IGNORECASE)
EU_DOI=re.compile(r'/10\.2908/(?:env_wasmun|cei_pc031)\Z',re.ASCII|re.IGNORECASE)
def structural_roots(url):
    u=urlsplit(canonical_url(url))
    # Do not let nonstandard ports or arbitrary host suffixes imply source identity.
    if u.netloc not in ('gov.uk','ec.europa.eu','doi.org'):return []
    path=unquote(u.path)
    if '\\' in path or any(x in ('.','..') for x in path.split('/')):return []
    if u.netloc=='gov.uk' and (DFT_ANNUAL.fullmatch(path) or DFT_PROVISIONAL.fullmatch(path)):return [DFT]
    if u.netloc=='ec.europa.eu' and EU_DATA.fullmatch(path):return [EU]
    if u.netloc=='doi.org' and EU_DOI.fullmatch(path):return [EU]
    return []
def extend(candidate,prior):
    if prior['admitted'] or prior['independence_verified']:raise ValueError('prior exceeds source exclusion scope')
    d=set(prior['direct_collisions']);l=set(prior['linked_collisions'])
    for u in candidate['source_urls']:l.update(structural_roots(u))
    l-=d
    return dict(excluded=bool(d or l),direct_collisions=sorted(d),linked_collisions=sorted(l),admitted=False,independence_verified=False)
def screen(candidate):return extend(candidate,old.screen(candidate))
def policy_exposure(candidate):return old.policy_exposure(candidate)
if __name__=='__main__':raise SystemExit('import-only diagnostic reference')
