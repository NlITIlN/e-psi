"""Local numerical source diagnostic under explicit hypothetical rounding assumptions."""
from pathlib import Path
from fractions import Fraction as F
import hashlib,json
from bs4 import BeautifulSoup
D=Path(__file__).resolve().parent;P=D.parent
META=D/'evidence/v36_dev163_source_retrieval.json';PIN='a15e9898ec6a175e0ea986535da5405c9d3238da36abf9a67e55c47a3cbf4f81'
PINS={'dft_road_traffic_2025_candidate_20261224.html':'82471d5dc1a76c29400bb942cc348d3c09d906ff3de079feced52c9e7e05f441','eurostat_municipal_waste_2024_candidate_20261224.html':'22f597f26635d9399080d5b6fb617f197bbf5e9091eaee58d72ee1712c47db5a','eurostat_copyright_policy_20261224.html':'5ef5d583d8dba794e6cda68ec6a26676b8b056a725a0fc1cbe9ebe99414324c2'}
def sha(b):return hashlib.sha256(b).hexdigest()
def require(ok,msg):
    if not ok:raise ValueError(msg)
def read(n):
    b=(P/n).read_bytes();require(sha(b)==PINS[n],n+' hash');return b
def soup(n):return BeautifulSoup(read(n),'html.parser')
def cells(t):return [[c.get_text(' ',strip=True) for c in r.find_all(['td','th'],recursive=False)] for r in t.select('tr')]
def audit():
    b=META.read_bytes();require(sha(b)==PIN,'retrieval pin');metadata=json.loads(b);verified={x['file']:x for x in metadata if x['captured']}
    require(len(metadata)==4 and set(verified)==set(PINS),'retrieval roster')
    for n,x in verified.items():require(x['status']==200 and x['sha256']==PINS[n] and x['bytes']==len(read(n)),'original binding')
    denial=[x for x in metadata if not x['captured']];require(len(denial)==1 and denial[0]['file']=='uk_ogl_v3_policy_20261224.html' and 'unexpected redirect' in denial[0]['error'],'OGL redirect not followed')
    d=soup('dft_road_traffic_2025_candidate_20261224.html');dt=d.get_text(' ',strip=True);require(all(x in dt for x in ('30 September 2026','Applies to England, Scotland and Wales','Open Government Licence v3.0','third party copyright','billion vehicle miles')),'DfT scope')
    tables=[cells(x) for x in d.select('table')];require(len(tables)==3,'DfT table count')
    require(tables[0][0][0]=='Vehicle type' and tables[0][1][0]=='All motor vehicle traffic' and tables[0][-1][0]=='Pedal cycles','DfT mode scope')
    require(tables[1][1][0]=='All roads' and tables[2][1][0]=='All roads in England','DfT geography scope')
    vals=lambda t:[F(x[1].split()[0]) for x in t[1:]]
    motor=vals(tables[0]);roads=vals(tables[1]);england=vals(tables[2]);require(motor==list(map(F,['342.6','262.4','58.8','16.3','2.0','3.0','3.7'])) and roads==list(map(F,['342.6','71.9','151.6','119.0'])) and england==list(map(F,['292.6','99.2','91.9','101.4'])),'exact source rows')
    # Hypothetical displayed tenth round-to-nearest: joint aggregate equality feasible with small perturbations.
    groups={'gb_motor':(motor[0],motor[1:-1]),'gb_road':(roads[0],roads[1:]),'england_road':(england[0],england[1:])};g={}
    for k,(total,parts) in groups.items():
        delta=total-sum(parts);require(delta==F('.1'),'display gap');adjust=delta/len(parts);w=[x+adjust for x in parts];require(sum(w)==total and all(abs(x-y)<F('.05') for x,y in zip(parts,w)),'rounding witness')
        g[k]=dict(displayed_total=str(total),displayed_component_sum=str(sum(parts)),gap=str(delta),hypothetical_exact_components=list(map(str,w)))
    e=soup('eurostat_municipal_waste_2024_candidate_20261224.html');t=e.get_text(' ',strip=True);pol=soup('eurostat_copyright_policy_20261224.html').get_text(' ',strip=True)
    require(all(x in t for x in ('30 March 2026','517 kg','511 kg','38 kg (+8%)','248 kg','48.1%','48.0%','246 kg','43.0% in 2014 (208 kg per person)','joint Eurostat-OECD Questionnaire','2023 data','industrial, agricultural, medical, construction and demolition waste')),'Eurostat published facts')
    require(all(x in pol for x in ('Reuse of statistical data','commercial or non-commercial','third-party','non-responsibility of Eurostat')),'Eurostat rights scope')
    # Displayed recycling/generated ratios, not the actual unrounded values or an inferred agency method.
    years={'2024':(517,248,F('48.1')),'2023':(511,246,F('48.0'))};r={}
    for yr,(den,num,pr) in years.items():
        lo=100*(F(num)-F('.5'))/(F(den)+F('.5'));hi=100*(F(num)+F('.5'))/(F(den)-F('.5'))
        require(lo<pr+F('.05') and hi>pr-F('.05'),'compatible nearest display')
        r[yr]=dict(displayed_ratio_percent=str(F(100*num,den)),reported_percent=str(pr),open_possible_ratio_bounds=[str(lo),str(hi)])
    # If reported +38 kg is nearest-integer rounding of g24-g14, then g14 in (478,480).
    # If 208 kg is nearest-integer rounding of r14, r14 >=207.5.
    # Thus 100*r14/g14 >207.5/480*100 >43.05; reported 43.0 cannot be obtained by this joint assumption.
    lower=100*F('207.5')/480;reported_upper=F('43.05');require(lower>reported_upper,'conditional 2014 incompatibility')
    return dict(schema='v36_dev163_european_aggregate_intake_v1',scope='local already-seen aggregate source candidates, not scientific sample or clearance',retrieval_sha256=PIN,original_and_policy_hashes=PINS,dft=dict(root='uk_dft_gb_road_traffic_estimates_series',reference_year=2025,updated='2026-09-30',licence_observed_in_publication=True,standalone_ogl_policy_captured=False,motor_total_billion='342.6',pedal_cycles_billion='3.7',display_rounding_witnesses=g),eurostat=dict(root='eurostat_env_wasmun_municipal_waste_series',news_date='2026-03-30',reference_year=2024,article_vintage_not_current_dataset=True,rounding_compatibility=r,conditional_2014_check=dict(assumed_same_scope_and_population=True,assumed_nearest_integer_kg_and_nearest_tenth_percent=True,implied_generated_kg_range_open=[478,480],strict_lower_recycling_percent=str(lower),reported_percent_upper=str(reported_upper),gap_lower_bound=str(lower-reported_upper),incompatible_under_assumptions=True,actual_cause_identified=False,actual_source_error_proven=False),third_party_image_excluded=True,joint_questionnaire=True),scientific_admission=False,independence_verified=False,legal_clearance=False,source_dispatch=False,model_training=False,calibration_access=False,holdout_access=False)
if __name__=='__main__':print(json.dumps(audit(),sort_keys=True,indent=2))
