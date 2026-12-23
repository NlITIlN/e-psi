"""Source registry to reporting boundary, no evaluation or scientific admission."""
from pathlib import Path
from collections import Counter
from fractions import Fraction as F
from b_runner_dev01 import BASE,sha,strict_json,canonical
from eval_exclusion_reference import canonical_url
from lineage_graph_dev07 import lineage_components
from statistical_applicability_dev95 import freeze,assess,digest,review_claim,REQUIRED
import a019_loc_bilingual_source_intake as loc
import dev78_eia_linked_reference as eia
import public_source_registry_dev53 as reg53

PINS={
    "evidence/v36_public_source_registry_dev77.json":"1001cf8efd11c2ae11cf3e869d17df9c97367fd39c98c4ed70f4a5ec19f975b6",
    "evidence/v36_eia_2024_linked_source_reference_dev78.json":"0ad651643ed59dbf02acf14b44dd9a102eaeae2a4df01ffcc356ef11433e2f67",
}
OUT=BASE/"evidence/v36_dev96_source_denominator.json"

def require(ok,msg):
    if not ok: raise ValueError(msg)

def pinned(p):
    b=(BASE/p).read_bytes()
    require(sha(b)==PINS[p],"pinned registry mismatch")
    return strict_json(b)

def registry():
    """Only known recorded source roots; no claim that absent links imply independence."""
    reg,linked=(pinned(p) for p in PINS)
    old=reg["prior_rows"]; added=reg["added_rows"]
    require(len(old)==21 and len(added)==3,"registry roster")
    rows={}
    edges=set()
    for x in old:
        r=x["root"]
        require(r not in rows,"duplicate root")
        require(all(x[k] is False for k in ("scientific_admission","legal_clearance",
                         "human_reference","independence_verified")),"unexpected clearance")
        require(x["exclude_future_calibration_holdout"] is True,"partition")
        rows[r]=dict(root=r,urls=x["urls"],kind="known_root",
            historical_component=x["known_lineage_component"],
            rights_disposition=x["future_use_disposition"],
            original_evidence="historical_hash" if x["original_check"] is not None else "summary_only",
            recorded_related_series=x["related_roots"],independence_verified=False,
            legal_clearance=False,human_reference=False,scientific_admission=False,
            exclude_future_calibration_holdout=True)
        for y in x["related_roots"]: edges.add(tuple(sorted((r,y))))
    for x in added:
        r=x["root"]
        require(r not in rows,"duplicate root")
        require(all(x[k] is False for k in ("scientific_admission","legal_clearance",
                         "human_reference","independent_lineage_verified","model_training")),"unexpected clearance")
        require(x["exclude_future_calibration_holdout"] is True,"partition")
        rows[r]=dict(root=r,urls=x["urls"],kind="known_root",historical_component=None,
            rights_disposition=x["future_use_disposition"],original_evidence="historical_hash",
            recorded_related_series=x["known_related_series"],independence_verified=False,
            legal_clearance=False,human_reference=False,scientific_admission=False,
            exclude_future_calibration_holdout=True)
    require(len(rows)==24 and len({*rows})==24,"root roster")
    _,components=lineage_components(rows,sorted(edges))
    require(all(components[x["root"]]==x["known_lineage_component"] for x in old),
            "old component discrepancy")
    require(linked["source_lineage"]["existing_root"]==eia.ROOT and
            linked["source_lineage"]["variant"]==eia.VARIANT and
            linked["source_lineage"]["new_independent_root"] is False,"EIA linkage")
    hit=linked["exact_positive_collision"]
    require(hit["excluded"] is True and hit["admitted"] is False and
            hit["independence_verified"] is False,"EIA exclusion")
    rows[eia.VARIANT]=dict(root=eia.VARIANT,urls=[eia.URL],kind="linked_variant",
        historical_component=eia.ROOT,rights_disposition="conditional_factual_summary_candidate_only_no_external_disclosure",
        original_evidence="historical_hash",recorded_related_series=[eia.ROOT],
        independence_verified=False,legal_clearance=False,human_reference=False,
        scientific_admission=False,exclude_future_calibration_holdout=True)
    edges.add(tuple(sorted((eia.ROOT,eia.VARIANT))))
    _,components=lineage_components(rows,sorted(edges))
    # Preserve exact known relations, including two linked BLS roots.
    urlmap={}
    for root,x in rows.items():
        for u in x["urls"]:
            u=canonical_url(u)
            urlmap.setdefault(u,set()).add(root)
        x["known_component"]=components[root]
    _,screen=loc.verify_receipts()
    nohit=screen["combined"]
    require(nohit["excluded"] is False and nohit["admitted"] is False and
            nohit["independence_verified"] is False,"LOC missing collision not clearance")
    return rows,components,urlmap,sorted(edges),dict(LOC=nohit,EIA=hit)

def report(observations):
    """Report synthetic diagnostic records referring only to actual registered provenance.

    No nominal CP denominator or bound is available for this registry. No scored
    outcomes, independent units, human reference, or rights clearance are claimed.
    """
    rows,components,urlmap,_,_=registry()
    require(type(observations) in (tuple,list),"record roster")
    ids=set();counts=Counter();rout=[]
    for row in observations:
        require(type(row) is dict and set(row)=={"record_id","root","url"},"record fields")
        i,r,u=(row[k] for k in ("record_id","root","url"))
        require(all(type(v) is str and v.strip()==v and v for v in (i,r,u)),"record ID")
        require(i not in ids and r in rows,"duplicate row or unknown root")
        ids.add(i);c=canonical_url(u)
        require(c in urlmap and r in urlmap[c],"root/URL binding mismatch")
        group=components[r];counts[group]+=1
        rout.append(dict(record_id=i,root=r,canonical_url=c,known_component=group,
            source_url_ambiguous=len(urlmap[c])>1,scientifically_admitted=False,
            independence_verified=False,rights_clearance=False,independent_unit_id=None))
    return dict(scope="synthetic_diagnostic_record_join_to_actual_provenance_registry_only",
        diagnostic_records=len(rout),distinct_registered_roots=len({x["root"] for x in rout}),
        represented_known_lineage_components=len(counts),known_component_record_counts=dict(sorted(counts.items())),
        rows=rout,nominal_n=None,nominal_cp_bound=None,nominal_fpr_pass=None,
        scientifically_admitted_units=0,independence_verified=False,scientific_acceptance=False,
        holdout_access=False,calibration_access=False,model_training=False)

def conditional_boundary(n):
    # Synthetic declaration-only conditional reference, not a population observation.
    names=["synthetic_family_"+str(i) for i in range(n)]
    units=[("synthetic_unit_"+str(i),v) for i,v in enumerate(names)]
    s=freeze("fpr",units,names,[],{"cap":"1/20","tail":"1/20"})
    c={k:review_claim(s,True,"f"*64) for k in REQUIRED["fpr"]}
    return assess(s,digest(s),[(u,False) for u,_ in units],c,finalized=True)

def build(local_root=BASE.parent):
    rows,components,urlmap,edges,screens=registry()
    # Read only exact locally referenced original bytes for four documents.
    l,_=loc.verify_receipts()
    for x in l["sources"]:loc.verify_original_bytes((local_root/x["file"]).read_bytes(),x)
    eia.verify_bytes((local_root/eia.RAW).read_bytes(),(local_root/eia.META).read_bytes())
    original=reg53.CHECKS["USGS"]
    b=(local_root/"usgs_mcs2025_lithium_candidate.pdf").read_bytes()
    require(len(b)==original["bytes"] and sha(b)==original["sha256"],"USGS original hash")
    local=[dict(root=loc.ROOT,url=x["url"],sha256=x["sha256"],bytes=x["bytes"]) for x in l["sources"]]
    local += [dict(root=eia.VARIANT,url=eia.URL,sha256=eia.RAW_SHA,bytes=59459),
        dict(root="usgs_mcs_lithium_series",url=rows["usgs_mcs_lithium_series"]["urls"][0],
             sha256=original["sha256"],bytes=original["bytes"])]
    for x in local:rows[x["root"]]["original_evidence"]="current_local_bytes_verified"
    repeated=[dict(record_id="synthetic_"+str(i),root=loc.ROOT,url=loc.URLS[i%2]) for i in range(59)]
    mixed=[dict(record_id="synthetic_LOC_EN",root=loc.ROOT,url=loc.URLS[0]),
        dict(record_id="synthetic_LOC_ES",root=loc.ROOT,url=loc.URLS[1]),
        dict(record_id="synthetic_EIA_original",root=eia.ROOT,url=rows[eia.ROOT]["urls"][0]),
        dict(record_id="synthetic_EIA_variant",root=eia.VARIANT,url=eia.URL),
        *[dict(record_id="synthetic_"+r,root=r,url=rows[r]["urls"][0]) for r in
           ("bls_april_2020_employment_snapshot","bls_atus_2025_cps_linked")]]
    a,b=conditional_boundary(58),conditional_boundary(59)
    require(a["arithmetic_result"]["sensitivity"]=="criterion_not_met" and
            b["arithmetic_result"]["sensitivity"]=="robust_pass","exact conditional boundary")
    return dict(schema="v36_dev96_source_denominator_v1",pins=PINS,
        counts=dict(known_roots=24,linked_variants=1,known_components=len(set(components.values())),
          roots_or_variants_by_original_evidence=dict(Counter(x["original_evidence"] for x in rows.values())),
          restricted_roots=sum(x["rights_disposition"]=="permission_review_before_additional_use" for x in rows.values()),
          local_original_documents=len(local),ambiguous_url_keys=sum(len(v)>1 for v in urlmap.values()),
          admitted=0),rows=[rows[k] for k in sorted(rows)],known_edges=edges,
        current_originals=local,actual_archived_screen_flags=screens,
        repeated_LOC_report=report(repeated),mixed_linked_report=report(mixed),
        synthetic_conditional_fpr_boundary=dict(n58=a,n59=b),
        known_graph_not_exhaustive=True,independence_verified=False,legal_clearance=False,
        human_reference=False,scientific_acceptance=False,model_training=False,
        holdout_access=False,calibration_access=False,no_model_dispatch=True)

if __name__=="__main__":
    d=build()
    OUT.open("xb").write(canonical(d))
    print(sha(OUT.read_bytes()),d["counts"],"repeat",d["repeated_LOC_report"]["diagnostic_records"],
          d["repeated_LOC_report"]["represented_known_lineage_components"],
          "mixed",d["mixed_linked_report"]["diagnostic_records"],d["mixed_linked_report"]["represented_known_lineage_components"])
