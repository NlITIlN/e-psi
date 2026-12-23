"""EIA 2024 linked source-only reference: not an independent root, no inference."""
from pathlib import Path
from html.parser import HTMLParser
from fractions import Fraction as F
import re
from b_runner_dev01 import BASE,sha,strict_json,canonical
from eval_exclusion_reference import evaluate,load,PATH as BLACKLIST_PATH
RAW='eia_us_electricity_profile_2024_candidate_20261223.html'
META='eia_us_electricity_profile_2024_candidate_20261223.meta.json'
RAW_SHA='933093319455707b76af30bab95ce5d2e597eab75eba2cd465fa3fd5b9c87f2f'
META_SHA='c420df42b57782d9d6cb042bdbae04bed2018c09a6c1783958715c462e1d77d8'
OUT=BASE/'evidence/v36_eia_2024_linked_source_reference_dev78.json'
URL='https://www.eia.gov/electricity/state/unitedstates/'
ROOT='eia_electricity_2023_feb2024'
VARIANT='eia_us_electricity_profile_2024_release_2025_11_10'
SUMMARY=('Selected published EIA US Electricity Profile 2024 figures from Table 1, released November 10, 2025. Net summer capacity in MW: total 1,230,416, utilities 624,145 and independent power/combined heat and power 606,272. Net generation in MWh: total 4,308,634,297, utilities 2,256,336,248 and independent power/combined heat and power 2,052,298,049. Retail sales in MWh: total 3,975,381,832, full-service 3,381,865,435, energy-only 593,516,397. Direct use 135,040,521 MWh. These are displayed figures; this selected table does not supply their exact unrounded values, a rounding convention or a complete energy-balance decomposition.')
class Rows(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.rows=[];self.row=None;self.cell=None;self.text=[]
    def handle_starttag(self,tag,attrs):
        if tag=='tr':self.row=[]
        elif tag in ('td','th') and self.row is not None:
            # HTML permits omitted closing td before the next cell.
            self.finish_cell();self.cell=[]
    def handle_data(self,d):
        self.text.append(d)
        if self.cell is not None:self.cell.append(d)
    def finish_cell(self):
        if self.cell is not None:
            self.row.append(' '.join(' '.join(self.cell).split()));self.cell=None
    def handle_endtag(self,tag):
        if tag in ('td','th'):self.finish_cell()
        elif tag=='tr' and self.row is not None:
            self.finish_cell();self.rows.append(tuple(self.row));self.row=None
EXPECTED={
 'capacity_MW':(('Net summer capacity (megawatts)','1,230,416'),('Electric utilities','624,145'),('IPP & CHP','606,272')),
 'generation_MWh':(('Net generation (megawatthours)','4,308,634,297'),('Electric utilities','2,256,336,248'),('IPP & CHP','2,052,298,049')),
 'retail_MWh':(('Total retail sales (megawatthours)','3,975,381,832'),('Full service provider sales','3,381,865,435'),('Energy-only provider sales','593,516,397')),
 'direct_MWh':(('Direct use (megawatthours)','135,040,521'),)
}
def require(ok,msg):
    if not ok:raise ValueError(msg)
def verify_bytes(b,meta_b):
    require(len(b)==59459 and sha(b)==RAW_SHA and sha(meta_b)==META_SHA,'original or metadata pin')
    m=strict_json(meta_b)
    require(m['url']==m['final_url']==URL and m['http_status']==200 and m['sha256']==RAW_SHA and m['bytes']==len(b) and m['content_type']=='text/html','source metadata')
    h=Rows();h.feed(b.decode('utf-8'));txt=' '.join(' '.join(h.text).split())
    require(all(x in txt for x in ('November 10, 2025','United States Electricity Profile 2024','EIA-860','EIA-861','EIA-923')),'release or survey scope')
    out={}
    for name,rows in EXPECTED.items():
        matches=[i for i in range(len(h.rows)) if tuple(h.rows[i:i+len(rows)])==rows]
        require(len(matches)==1,'unique ordered table section '+name)
        out[name]=[int(r[1].replace(',','')) for r in rows]
    return m,out
def candidate():
    return dict(root=VARIANT,aliases=[ROOT],source_urls=[URL],source_text=SUMMARY,template_ids=['eia_2024_linked_displayed_sum_units_dev78'],template_skeleton='published capacity MW versus generation and retail MWh; exact displayed sums versus unrounded identification; energy residual not identified as loss',lineage_reviewed=True,source_snapshot_sha256=RAW_SHA)
def arithmetic(values):
    total,x,y=values['capacity_MW'];gen,gu,gp=values['generation_MWh'];ret,rf,re_=values['retail_MWh'];direct,=values['direct_MWh']
    require((x+y-total,gu+gp-gen,rf+re_-ret)==(1,0,0),'displayed differences')
    residual=gen-ret-direct
    require(residual==198211944,'displayed arithmetic residual')
    # Hypothetical independently rounded components and total: exact rational witnesses.
    # This proves possibility, not the actual source's unstated process or values.
    witnesses=[(F('624144.6'),F('606271.6')),(F('624144.7'),F('606271.7'))]
    for a,b in witnesses:
        require((round(a),round(b),round(a+b))==(x,y,total),'hypothetical rounding compatibility')
    require(sum(witnesses[0])!=sum(witnesses[1]),'exact hidden total nonidentification')
    return dict(capacity_displayed_component_sum_MW=x+y,capacity_displayed_difference_MW=x+y-total,
       generation_displayed_component_sum_MWh=gu+gp,generation_displayed_difference_MWh=gu+gp-gen,
       retail_displayed_component_sum_MWh=rf+re_,retail_displayed_difference_MWh=rf+re_-ret,
       retail_plus_direct_displayed_MWh=ret+direct,generation_minus_retail_direct_displayed_MWh=residual,
       capacity_hypothetical_nearest_whole_witnesses=[dict(a=str(a),b=str(b),total=str(a+b)) for a,b in witnesses],
       hypothetical_additive_residual_decompositions=[[0,residual],[residual,0]],rounding_cause_identified=False,
       exact_unrounded_capacity_identified=False,loss_or_complete_balance_identified=False)
def build(root=BASE.parent):
    meta,values=verify_bytes((root/RAW).read_bytes(),(root/META).read_bytes())
    # One known positive collision is sufficient to block admission. This is not a full prior traversal.
    blacklist=load(BLACKLIST_PATH);c=candidate();hit=evaluate(c,blacklist)
    require(hit['excluded'] and ROOT in hit['collisions'] and not hit['admitted'] and not hit['independence_verified'],'known source family exclusion')
    return dict(schema='v36_dev78_eia_linked_reference_v1',candidate=c,source=meta,table_values=values,reference=arithmetic(values),
      rights=dict(policy='https://www.eia.gov/about/copyrights_reuse.php',scope='dated attribution to US EIA, own wording of official factual figures, no logos/photos/full HTML redistribution or external disclosure; no blanket legal clearance'),
      source_lineage=dict(existing_root=ROOT,variant=VARIANT,reason='same agency US national electricity statistics, conservative same-component linkage pending more granular upstream audit',new_independent_root=False,exclude_future_calibration_holdout=True),
      exact_positive_collision=hit,blacklist_sha256=sha((BASE/BLACKLIST_PATH).read_bytes()),full_prior_traversal=False,
      scope='source/reference only; exact positive collision is sufficient to reject any new independent admission; not a model trial',model_dispatch=False,model_training=False,scientific_acceptance=False,independence_verified=False,admitted=False)
if __name__=='__main__':
    d=build();OUT.open('xb').write(canonical(d));print(sha(OUT.read_bytes()),d['reference'],d['exact_positive_collision'])
