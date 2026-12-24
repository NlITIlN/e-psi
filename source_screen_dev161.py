"""Append-only discovery reservations; original retrieval denied, no fabricated data."""
from b_runner_dev01 import BASE,sha,strict_json
from eval_exclusion_reference import evaluate,canonical_url
import source_screen_dev154 as old
SCOPE=BASE/'docs/v36_dev160_source_scope.md';SCOPE_PIN='5c3b42a60c5b5dec4a228b04f07ed2d1be6153f77cd5cc650d336118fff50204'
RETRIEVAL=BASE/'evidence/v36_dev161_source_retrieval.json';PIN='046f7a371629c41201602a7c1e81fbec6c53f83f313bf14629117dac7ef382c7'
def require(ok,msg):
    if not ok:raise ValueError(msg)
def verify():
    require(sha(SCOPE.read_bytes())==SCOPE_PIN,'scope pin');b=RETRIEVAL.read_bytes();require(sha(b)==PIN,'retrieval pin');d=strict_json(b)
    require(len(d)==5 and all(x['status']==403 and x['captured'] is False and 'sha256' not in x and 'bytes' not in x for x in d),'retrieval denied, not source snapshot')
    return d

def exposures():
    verify();data=[('gao_agency_performance_accountability_series',['GAO Agency-wide Summary of Annual Measures and Targets','GAO Performance and Accountability Report','GAO financial benefits performance'],['https://www.gao.gov/about/what-gao-does/performance','https://www.gao.gov/products/gao-26-900644','https://www.gao.gov/assets/gao-26-900644.pdf','https://files.gao.gov/reports/GAO-27-900726/index.html','https://www.gao.gov/press-release/gao-reports-62.7-billion-financial-benefits-fiscal-year-2025','https://www.gao.gov/press-release/gao-reports-62.5-billion-financial-benefits-fiscal-year-2026','https://www.gao.gov/blog/gaos-fy-2025-report-card-what-we-did-improve-federal-programs-and-save-billions-dollars','https://www.gao.gov/products/gao-26-900719','https://www.gao.gov/products/gao-25-107604','https://files.gao.gov/reports/GAO-25-107604/index.html','https://www.gao.gov/products/gao-26-108932']),('us_mint_circulating_coin_production_series',['US Mint circulating coin production','United States Mint production and sales figures'],['https://www.usmint.gov/content/dam/usmint/data/tidy/circulating-coins.csv','https://www.usmint.gov/about/production-sales-figures/circulating-coins-production/','https://www.usmint.gov/about/production-sales-figures','https://www.usmint.gov/content/usmint/us/en/about/production-sales-figures.html','https://www.usmint.gov/content/dam/usmint/reports/2025-annual-report.pdf','https://www.usmint.gov/content/usmint/us/en/news/press-releases/united-states-mint-hosts-historic-ceremonial-strike-for-final-production-of-the-circulating-one-cent-coin.html']),('fcc_internet_access_services_bdc_series',['FCC Internet Access Services report','FCC Broadband Data Collection','FCC Communications Marketplace Report'],['https://docs.fcc.gov/public/attachments/DOC-405488A1.pdf','https://docs.fcc.gov/public/attachments/FCC-24-136A1_Rcd.pdf','https://docs.fcc.gov/public/attachments/DA-26-333A1.pdf','https://help.bdc.fcc.gov/hc/en-us/articles/13532984820379-What-s-on-the-National-Broadband-Map','https://help.bdc.fcc.gov/hc/en-us/articles/10476040597787-How-to-Submit-an-Availability-Challenge','https://help.bdc.fcc.gov/hc/en-us/articles/11749189297947-Which-Version-of-the-Fabric-Should-I-Use'])]
    return [dict(root=root,group='discovery_only_unverified',aliases=aliases,urls=[canonical_url(u) for u in urls],normalized_content_sha256=[],templates=[]) for root,aliases,urls in data]
def apply_reservations(candidate,prior):
    direct=set(prior['direct_collisions'])|set(evaluate(candidate,{'blocks':exposures()})['collisions']);linked=set(prior['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),admitted=False,independence_verified=False)
def screen(candidate):return apply_reservations(candidate,old.screen(candidate))
def policy_exposure(candidate):
    urls={canonical_url(u) for u in candidate['source_urls']};p={canonical_url(x) for x in ('https://www.gao.gov/copyright','https://www.usmint.gov/data','https://www.usmint.gov/resources/terms-of-use','https://wireless.fcc.gov/webpolicies.html')}
    return sorted(set(old.policy_exposure(candidate))|(urls&p))
