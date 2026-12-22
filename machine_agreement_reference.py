"""Descriptive nominal agreement on existing frozen machine annotations, not human alpha."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from pathlib import Path
import json
from c_live_descriptive import join as c_join
BASE=Path(__file__).parent

def load(p):return json.loads((BASE/p).read_bytes())
def alpha(rows):
    """Krippendorff nominal coincidence weighting; None is genuinely unavailable, not a class."""
    units=[list(r) for r in rows]; active=[]; totals=Counter(); dis=F(); n=0
    for u in units:
        v=[x for x in u if x is not None];m=len(v)
        if m<2:continue
        c=Counter(v);active.append(v);totals.update(c);n+=m
        dis+=F(m*m-sum(x*x for x in c.values()),m-1)
    observed=dis/n if n else None
    expected=F(n*n-sum(x*x for x in totals.values()),n*(n-1)) if n>1 else None
    a=None if expected is None or expected==0 else 1-observed/expected
    return dict(units=len(units),pairable_units=len(active),ratings_planned=sum(len(u) for u in units),ratings_missing=sum(x is None for u in units for x in u),pairable_ratings=n,category_counts=dict(totals),all_available_unanimous=sum(len(set(v))==1 for v in active),Do=None if observed is None else str(observed),De=None if expected is None else str(expected),alpha=None if a is None else str(a),undefined_reason='no_variation' if expected==0 else 'insufficient_pairable_ratings' if expected is None else None)

def a004():
    fix=load('fixtures/task_a_source_backed_a004.json'); rec=load('evidence/v36_a004_machine_annotation_2026-12-22.json');table={}
    for p,r in rec['providers'].items():
        ids={x['blind_id']:x['case_id'] for x in fix['dispatch_manifest'][p]};table[p]={ids[x['blind_id']]:x for x in r['verdicts']}
    cases=[x['id'] for x in fix['cases']];assert all(set(t)==set(cases) for t in table.values())
    out={k:alpha([[t[i][k] for t in table.values()] for i in cases]) for k in ('x','o','u')}
    out['full_slot_coverage_matrix']='unavailable (only selected discrepancy excerpts preserved)';return out

def a005():
    fix=load('fixtures/task_a_source_backed_a005.json');rec=load('evidence/v36_a005_machine_annotation_2026-12-22.json');table={p:{x['case_id']:x for x in a['rows']} for p,a in rec['providers'].items()};cases=[x['id'] for x in fix['cases']];assert all(set(t)==set(cases) for t in table.values())
    family={x['id']:x['family'] for x in fix['cases']};out={k:alpha([[t[i]['key'][j] for t in table.values()] for i in cases]) for j,k in enumerate(('x','o','u'))};out['qualifier_including_not_applicable']=alpha([[t[i]['qualifier'] for t in table.values()] for i in cases]);out['qualifier_applicability']=alpha([['NA' if t[i]['qualifier']=='not_applicable' else 'applicable' for t in table.values()] for i in cases]);out['qualifier_conditional_on_applicable_votes']=alpha([[None if t[i]['qualifier']=='not_applicable' else t[i]['qualifier'] for t in table.values()] for i in cases]);
    bad={(p,ident,slot) for p,ident,slot,_ in rec['substring_discrepancies']};cov=defaultdict(list);qualified=defaultdict(list)
    for i in cases:
        slots=set(next(iter(table.values()))[i]['coverage']);assert all(set(t[i]['coverage'])==slots for t in table.values())
        for slot in sorted(slots):
            tag=family[i]+':'+slot;cov[tag].append([t[i]['coverage'][slot] for t in table.values()]);qualified[tag].append([None if (p,t[i]['blind_id'],slot) in bad else t[i]['coverage'][slot] for p,t in table.items()])
    out['named_slot_coverage']={k:alpha(v) for k,v in sorted(cov.items())};out['quote_qualified_coverage']={k:alpha(v) for k,v in sorted(qualified.items())};out['pooled_coverage_diagnostic_only']=alpha([r for v in cov.values() for r in v]);return out

def c_live():
    records=c_join(load('evidence/v36_c_live_2026-12-22.json'),load('evidence/v36_c_live_annotations_2026-12-22.json'));out={}
    for field in ('coverage','fidelity','retained'):
        out[field]=alpha([[x[field] for x in r['votes'].values()] for r in records]);out[field+'_quote_qualified']=alpha([[None if x['coverage']!='absent' and (not x['quotes'] or any(s!='exact' for s in x['quote_status'])) else x[field] for x in r['votes'].values()] for r in records]);out[field+'_by_polarity']={p:alpha([[x[field] for x in r['votes'].values()] for r in records if r['polarity']==p]) for p in sorted({r['polarity'] for r in records})}
    return out

def c_rubric():
    rs=load('evidence/v36_c_rubric_comparison_2026-12-22.json')['rows'];return {k:alpha([[v[k] if v['quote_valid'] else None for v in r['providers'].values()] for r in rs]) for k in ('coverage','fidelity','retained')}

def report():return dict(scope='descriptive_machine_rater_agreement_only',human_gold=False,scientific_acceptance=False,independence_claimed=False,notes='Undefined alpha when expected disagreement is zero; report raw agreement. Categories and named slots not conflated. NA is observed applicability, not missing except in conditional qualifier analysis. Quote-qualified unavailable judgments are missing, not negative. No empirical confidence interval from correlated authored cases.',A004=a004(),A005=a005(),C_live=c_live(),C_rubric=c_rubric())
if __name__=='__main__':
    d=report(); dst=BASE/'evidence'/'v36_machine_agreement_2026-12-23.json'
    with dst.open('x',encoding='utf8') as f:json.dump(d,f,indent=2);f.write('\n')
    for k in ('A004','A005','C_live','C_rubric'):
        print(k,{a:(v['alpha'],v['all_available_unanimous'],v['pairable_units']) for a,v in d[k].items() if isinstance(v,dict) and 'alpha' in v});
        if k=='A005':print('named slots',[(a,v['alpha'],v['all_available_unanimous'],v['units']) for a,v in d[k]['named_slot_coverage'].items()])
