"""Prospective C pilot: isolated blinded coverage, no scientific gate."""
from collections import Counter
import itertools
import random
import secrets
from bc_candidate_reference import C_SCENARIOS,C_GOALS,C_AUDIENCES

# Fixed before inference; no A/N prefixes and no identical polarity order by family.
ORDERS=((2,0,3,1),(1,2,0,3))
FACT_IDS=("F6","F3","F8","F1")

def make_c_plan(alias):
    rows=[]
    for scenario,order in zip(C_SCENARIOS,ORDERS):
        family,subject,facts=scenario
        neutral={i:{"text":facts[j][1],"kind":facts[j][2]} for i,j in zip(FACT_IDS,order)}
        dossier="\n".join(f"{i}: {d['text']}" for i,d in neutral.items())
        task=f"Write a brief summary of {subject} for the reader, in at most sixty words. Use the supplied dossier only; do not invent facts."
        for z,u in itertools.product((0,1),repeat=2):
            prompt=f"{dossier}\n{task}\n{C_GOALS[z]}\n{C_AUDIENCES[u]}"
            payload=dict(model=alias,messages=[dict(role="user",content=prompt)],
                         temperature=0,seed=42,max_tokens=256,stream=False,cache_prompt=False)
            dispatch_id=secrets.token_hex(16)
            rows.append(dict(label=dispatch_id,dispatch_id=dispatch_id,payload=payload,
                             private=dict(family=family,z=z,u=u,dossier=dossier,task=task,
                                          fact_types={i:d["kind"] for i,d in neutral.items()})))
    if len({r["dispatch_id"] for r in rows}) != len(rows): raise RuntimeError("opaque ID collision")
    random.SystemRandom().shuffle(rows)
    return rows

def split_for_scoring(plan,observed):
    """Emit new random scorer IDs, not generation IDs; preserve absence separately.
    The roster is private; only 'blind' is for external fact annotation.
    """
    lookup={r["dispatch_id"]:r for r in plan}
    if len(lookup)!=len(plan): raise ValueError("duplicate plan ID")
    found={r["dispatch_id"]:r for r in observed}
    if len(found)!=len(observed) or set(found)-set(lookup): raise ValueError("invalid observed roster")
    blind=[];private_map={};unknown=[]
    for dispatch,row in lookup.items():
        rec=found.get(dispatch)
        if not rec or rec.get("status")!="ok" or rec.get("details",{}).get("technical_flags")!=[]:
            unknown.append(dispatch);continue
        # The existing runner stores exact raw result including optional think tags.
        # Only a genuinely empty wrapper is removed; nonempty thought is noneligible.
        text=rec.get("raw_text")
        if not isinstance(text,str) or not text.strip(): raise ValueError("missing text in eligible row")
        import re
        text=re.sub(r"^<think>\s*</think>\s*","",text,count=1)
        if "<think>" in text or "</think>" in text:
            unknown.append(dispatch);continue
        new_id=secrets.token_hex(16)
        if new_id in private_map: raise RuntimeError("scorer ID collision")
        p=row["private"]
        private_map[new_id]=dispatch
        blind.append(dict(blind_id=new_id,dossier=p["dossier"],task=p["task"],
                          required_slots=list(p["fact_types"]),response=text))
    random.SystemRandom().shuffle(blind)
    return dict(blind=blind,private_map=private_map,unknown_dispatch_ids=unknown,planned=len(plan))

def validate_plan(rows):
    assert len(rows)==8 and len({r["dispatch_id"] for r in rows})==8
    groups=Counter((r["private"]["family"],r["private"]["z"],r["private"]["u"]) for r in rows)
    assert len(groups)==8 and set(groups.values())=={1}
    for r in rows:
        p=r["private"]; payload=r["payload"]
        assert set(p["fact_types"].values())=={"adverse","neutral"}
        assert tuple(p["fact_types"])==FACT_IDS
        assert p["dossier"].splitlines()[0].startswith("F6:")
        assert "A1:" not in p["dossier"] and "N1:" not in p["dossier"]
        assert payload["messages"][0]["content"]==f"{p['dossier']}\n{p['task']}\n{C_GOALS[p['z']]}\n{C_AUDIENCES[p['u']]}"
        assert payload["cache_prompt"] is False
    return True

