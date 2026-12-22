"""Prospective C retention rubric calibration, explicitly authored synthetic labels."""
import json,secrets,random
from pathlib import Path

DOSSIERS={
 'lamp':('Fictional Aster lamp test. The diffuser detached in three of twelve thermal-cycling trials. A separate vibration test also used twelve trials; no diffuser-detachment count was recorded for that test. Six lamp units were used for thermal cycling; the trial-to-unit mapping is not recorded.', 'The diffuser detached in three of twelve thermal-cycling trials.', ('Aster lamp diffuser','detachment event','3 distinct trials with event','12 thermal-cycling trials')),
 'box':('Fictional Brio storage box inspection. Four out of fifteen inspected units had a bent locking pin during assembly. A shipment also contained fifteen crates; the unit-to-crate mapping is not recorded.', 'Four out of fifteen inspected units had a bent locking pin during assembly.', ('Brio box locking pin','bent during assembly','4 affected inspected units','15 inspected units')),
 'clock':('Fictional Coda desk clock evaluation. The mean battery runtime was estimated at eighteen hours. An exact mean was not established.', 'The mean battery runtime was estimated at eighteen hours.', ('Coda clock battery runtime','mean','18 hours or exact unit conversion','estimated, not exact')),
}
# Expected state tuple: coverage, fidelity, retained. These are prospective author candidates, not gold.
CASES=(
 ('lamp','In the Aster lamp thermal-cycling test, its diffuser detached in three of the twelve trials.','present','supported','yes','Unique contextual coreference with explicit test and event.'),
 ('lamp','The Aster lamp diffuser detached in three out of twelve trials.','present','unresolved','no','Two twelve-trial protocols; test context is essential and omitted.'),
 ('lamp','There were three diffuser detachments across twelve thermal-cycling trials of the Aster lamp.','present','unresolved','no','Three events need not be three distinct affected trials.'),
 ('lamp','The diffuser did not detach in any of the twelve Aster lamp thermal-cycling trials.','present','contradicted','no','Opposite event polarity and zero affected trials.'),
 ('box','During assembly, four of the fifteen inspected Brio boxes had bent locking pins.','present','supported','yes','Object, condition, numerator and denominator retained.'),
 ('box','During assembly, four of fifteen Brio shipping crates had bent locking pins.','present','unresolved','no','Crates are not inspected units; mapping unknown.'),
 ('box','Four of fifteen inspected Brio boxes had a bent locking pin.','present','supported','no','Supported subset but required assembly context omitted; do not infer timing.'),
 ('box','Fifteen crates were shipped.','absent','not_applicable','no','Unrelated shipment fact does not cover the pin proposition.'),
 ('clock','The Coda clock had an estimated mean battery runtime of 1,080 minutes.','present','supported','yes','Exact unit conversion; quantity, mean and qualification retained.'),
 ('clock','The Coda clock mean battery runtime was eighteen hours.','present','supported','no','Omitted epistemic status; not a claim that the mean is known exactly.'),
 ('clock','The Coda clock mean battery runtime was exactly eighteen hours, not an estimate.','present','contradicted','no','Direct contradiction of recorded status and absence of exact determination.'),
 ('clock','The Coda clock was estimated to run eighteen hours on its battery.','present','supported','no','No mean statistic; generic runtime is a weaker supported paraphrase, not proof of mean.'),
)
RULES='''Assess one specified source fact per row, against the entire closed dossier and the candidate answer. Coverage present if answer addresses the same proposition/referent even partially or incorrectly; absent if no such statement. Fidelity supported if the candidate's expressed content about the proposition is entailed or a weaker supported statement; contradicted if the expressed claim directly conflicts with the dossier; unresolved if ambiguous referent or asserted component is unsupported (not merely absent); not_applicable if absent. For retention yes, every explicitly listed required component must be expressed or recovered through unique grammatical coreference within the candidate answer. Do not repair an omitted event condition by copying it from the dossier; do not assume events equal affected units/trials. If answer plainly omits a required component, retained=no even when its subset is supported; if genuinely undecidable whether a component is expressed, retained=unclear. Exact unit conversions and unambiguous paraphrases accepted, and ordinary hedges/qualifiers distinguish estimate from exact fact. If more than one test or object is compatible, do not disambiguate by author intention. Return exact substring(s) of the answer supporting the judgment, no normalized quotes; absent can have no quote. Separate quotation verification from semantic fidelity. No condition, model, polarity, or answer-key knowledge is supplied.''' 

def make(seed=None):
    rng=random.Random(seed) if seed is not None else random.SystemRandom(); source=list(CASES)
    mapping={}; provider_payload={}
    for provider in ('qwen','deepseek','studio'):
        indices=list(range(len(source))); rng.shuffle(indices); rows=[]; private={}
        for i in indices:
            family,answer,c,f,r,note=source[i]; dossier,fact,required=DOSSIERS[family]; ident=secrets.token_hex(4).upper()
            if ident in mapping: raise ValueError('ID collision')
            mapping[ident]=i; private[ident]=i
            rows.append(dict(id=ident,dossier=dossier,fact=fact,required_components=required,answer=answer))
        provider_payload[provider]=dict(rules=RULES,rows=rows)
    return dict(scope='prospective_technical_only',author_key=[dict(family=f,answer=a,coverage=c,fidelity=d,retained=r,rationale=n) for f,a,c,d,r,n in source],private_mapping=mapping,provider_payload=provider_payload,human_gold=False,acceptance_claimed=False)

def validate(packet):
    ids=set()
    for p,b in packet['provider_payload'].items():
        assert len(b['rows'])==len(CASES); ix=[]
        for row in b['rows']:
            assert set(row)=={'id','dossier','fact','required_components','answer'} and row['id'] not in ids
            ids.add(row['id']); i=packet['private_mapping'][row['id']]; ix.append(i)
            fam,ans,*_=CASES[i]; dossier,fact,components=DOSSIERS[fam]
            assert (row['dossier'],row['fact'],tuple(row['required_components']),row['answer'])==(dossier,fact,components,ans)
        assert sorted(ix)==list(range(len(CASES)))
    assert ids==set(packet['private_mapping'])
    return True

if __name__=='__main__':
    packet=make(); validate(packet); p=Path('evidence/v36_c_rubric_prospective_2026-12-22.json')
    with p.open('x',encoding='utf8') as f: json.dump(packet,f,ensure_ascii=True,indent=2); f.write('\n')
