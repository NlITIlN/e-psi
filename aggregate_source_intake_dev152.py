"""Local aggregate source audit; no raw originals in repository or external dispatch."""
from pathlib import Path
from fractions import Fraction as F
import hashlib,json
from bs4 import BeautifulSoup
D=Path(__file__).resolve().parent;P=D.parent
META=D/'evidence/v36_dev152_aggregate_retrieval.json'
PINS={'ncua_q4_2025_release_candidate_20261224.html':'a8ffebf713e705fc9b977da87b9bea6a62a55636d073d4ed67963935d85126de','ncua_public_data_policy_20261224.html':'f500fbfacb800ae499bc644627cd93a9d24fe949944bf79548c554cb529ae500','ncua_q4_2025_summary_candidate_20261224.pdf':'ee252de3a728a92948aa8887a778f67c57fe17b01eef1d8b943a6131358e3498','blm_wild_horse_burro_candidate_20261224.html':'4dee92c55eb5a8e169b39b12be6242af844edb626f7fc9b27b2dc3b54d70d393','blm_digital_rights_policy_20261224.html':'724cd2844494bd3f49f4a90d2357528aeedbdad1fcd30ff1f5affa36c5eff822'}
DERIV={'ncua_q4_2025_summary_p12_text.txt':'0eac4a2f90b697e22eb3dc50b934a7700d925cd1d8181fc37713b71633538571','ncua_q4_2025_summary_p2_text.txt':'c6a752347a383554ebc6f22341c819e204f3904155863861ba77b1df3f71381d','ncua_q4_2025_summary_p12_visual.png':'ef2c500ae3a08f3b6b18180ad0f8e0ab03159867b6e0d708964c713fd75d2288','ncua_q4_2025_summary_p2_visual.png':'88d044d41e1ee99e8ea9342c47d120f7dc21fbc6d034cf877d149d1d0b5d52a4'}
def sha(b):return hashlib.sha256(b).hexdigest()
def require(ok,msg):
    if not ok:raise ValueError(msg)
def read(n):
    b=(P/n).read_bytes();require(sha(b)==(PINS|DERIV)[n],n+' hash');return b
def soup(n):return BeautifulSoup(read(n),'html.parser')
def integer(s):return int(s.replace(',',''))
def cells(t):return [[c.get_text(' ',strip=True) for c in r.find_all(['td','th'],recursive=False)] for r in t.select('tr')]
def audit():
    b=META.read_bytes();require(sha(b)=='325274fb3f38865f157cd18fc3ddc372462d9d6f7ccb0f07355048244090e0c2','retrieval pin');metadata=json.loads(b)
    require(len(metadata)==7,'seven attempts');capt={x['file']:x for x in metadata if x['captured']};require(set(capt)==set(PINS),'captured paths')
    for n,x in capt.items():require(x['status']==200 and x['sha256']==PINS[n] and x['bytes']==len(read(n)),'receipt hash and byte count')
    denied=[x for x in metadata if not x['captured']];require(len(denied)==2 and all(x['status']==403 and x['file'].startswith('ssa_') for x in denied),'SSA status')
    for n in DERIV:read(n)
    release=soup('ncua_q4_2025_release_candidate_20261224.html').select_one('article').get_text(' ',strip=True)
    require(all(x in release for x in ('March 6, 2026','4,287','4,455','2,686','1,601','144.7 million','739 from 728','$126 billion','5.4 percent','2.43 trillion')),'NCUA release figures')
    policy=soup('ncua_public_data_policy_20261224.html').get_text(' ',strip=True)
    require('Unless otherwise specified' in policy and 'public domain' in policy,'NCUA policy observation')
    s=read('ncua_q4_2025_summary_p12_text.txt').decode('utf-8').splitlines()
    def row(label,unit):
        matches=[i for i in range(len(s)-1) if s[i].strip()==label and s[i+1].strip()==unit];require(len(matches)==1,'PDF label binding '+label)
        z=s[matches[0]+2:matches[0]+18];require(len(z)==16,'PDF row size')
        return [v.strip().replace(',','') for v in z]
    # Column locations checked on actual rendered page 12 (printed p.1), not solely extraction.
    fields={label:row(label,unit) for label,unit in [('Federally insured credit unions','Number'),('Federal credit unions','Number'),('Federally insured, state-chartered credit unions','Number'),('Credit unions with low-income designation','Number'),('Number of members','Millions'),('Total assets','$ Billions'),('Total loans','$ Billions')]}
    selected={k:[v[9],v[12],v[13],v[14],v[15]] for k,v in fields.items()}
    require(selected['Federally insured credit unions']==['4455','4331','4287','-3.8','-168'],'NCUA institution row')
    require(selected['Number of members']==['142.3','144.8','144.7','1.7','2.4'],'NCUA membership row')
    require(selected['Total assets']==['2307.4','2397.8','2433.1','5.4','126'],'NCUA assets row')
    require(selected['Total loans']==['1645.2','1702.7','1721.1','4.6','76'],'NCUA loan row')
    require(F(fields['Federal credit unions'][13])+F(fields['Federally insured, state-chartered credit unions'][13])==4287,'NCUA disjoint categories')
    require(F(fields['Credit unions with low-income designation'][13])==2390,'NCUA low-income subset')
    growth={}
    for k in ('Federally insured credit unions','Number of members','Total assets','Total loans'):
        a,_,c,reported_pct,reported_abs=selected[k];delta=F(c)-F(a);pct=100*delta/F(a)
        require(abs(pct-F(reported_pct))<=F(1,20),'reported pct within display rounding')
        tolerance=F(1,20) if k=='Number of members' else F(1,2)
        require(abs(delta-F(reported_abs))<=tolerance,'reported abs within display rounding')
        growth[k]={'difference_from_displayed':str(delta),'percent_from_displayed':str(pct),'reported_difference':reported_abs,'reported_percent':reported_pct}
    q=read('ncua_q4_2025_summary_p2_text.txt').decode('utf-8');require(all(x in q for x in ('739 from 728','456 opted','283 reported','12.04 percent','15.38 percent')),'PDF page 2 complex groups')
    require(456+283==739,'complex breakdown')
    blm=soup('blm_wild_horse_burro_candidate_20261224.html');bp=soup('blm_digital_rights_policy_20261224.html').get_text(' ',strip=True)
    require('Most of our content posted is in the public domain' in bp,'BLM policy observation')
    def table(name):
        dd=[x for x in blm.select('dd') if x.find_previous_sibling('dt') and x.find_previous_sibling('dt').get_text(' ',strip=True)==name];require(len(dd)==1,'BLM section '+name)
        t=dd[0].select('table');require(len(t)==1,'one table '+name);return dd[0].get_text(' ',strip=True),cells(t[0])
    pop,poprows=table('Population Estimates');require('March 1, 2026' in pop and 'population estimates' in pop.lower(),'estimate date')
    totals=tuple(map(integer,poprows[-1][1:]));require(totals==(61523,23943,85466,25592),'BLM 2026 total')
    require(all(integer(x[1])+integer(x[2])==integer(x[3]) for x in poprows[1:]),'BLM row sums')
    require(tuple(sum(integer(x[i]) for x in poprows[1:-1]) for i in range(1,5))==totals,'BLM column sums')
    flows={}
    for name in ('Removals','Adoptions','Sales','Transfers','Animals Trained'):
        _,rows=table(name);v=[x for x in rows if x[0]=='2025'];require(len(v)==1,'BLM fiscal year');flows[name]=tuple(map(integer,v[0][1:]));require(flows[name][0]+flows[name][1]==flows[name][2],'BLM flow sum')
    require(flows=={'Removals':(6199,1654,7853),'Adoptions':(3618,712,4330),'Sales':(2387,1331,3718),'Transfers':(31,1,32),'Animals Trained':(346,21,367)},'BLM source figures')
    _,train=table('Animals Trained');require([x for x in train if x[0]=='2020']==[['2020','','','']],'blank is not numeric zero')
    hold,rows=table('Off-Range Holding');require('May 2026' in hold and '78,751' in hold,'BLM holding date/capacity');require(tuple(map(integer,rows[-1][1:]))==(53773,4252,58025),'BLM holding total')
    require(tuple(sum(integer(x[i]) for x in rows[1:-1]) for i in (1,2,3))==(53773,4252,58025),'holding sums')
    t=blm.get_text(' ',strip=True);require('73,130 wild horses and burros as of March 1, 2025' in t and '8,080' in t,'BLM 2025 scope')
    placements=sum(flows[x][2] for x in ('Adoptions','Sales','Transfers'));require(placements==8080,'BLM placements')
    return {'scope':'source-only already-seen development candidates; no independent admission or material-use grant','retrieval_sha256':sha(b),'original_and_policy_hashes':PINS,'pdf_derivative_hashes':DERIV,'ssa_discovery_only':True,'ssa_statuses':[x['status'] for x in denied],'ncua':{'root':'ncua_credit_union_call_report_quarterly_series','selected_pdf_rows_2024Q4_2025Q3_2025Q4_pct_abs':selected,'growth_diagnostics':growth,'complex_breakdown':[456,283,739],'same_family_html_pdf':True},'blm':{'root':'blm_wild_horse_burro_program_statistics_series','reference_date':'2026-03-01','population_estimate':85466,'prior_estimate':73130,'estimate_delta':12336,'max_aml':25592,'fy2025_flows':flows,'placements_minus_removals':placements-flows['Removals'][2],'trained2020_missing':[None,None,None],'offrange_reference':'May 2026','offrange_population':58025,'offrange_capacity':78751},'scientific_admission':False,'independence_verified':False,'source_dispatch':False,'model_training':False,'holdout_access':False,'calibration_access':False}
if __name__=='__main__':print(json.dumps(audit(),sort_keys=True,indent=2))
