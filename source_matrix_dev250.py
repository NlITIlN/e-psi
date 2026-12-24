"""Offline reconciliation of immutable exploratory UK annual-report receipts."""
from pathlib import Path
import copy, hashlib, json, re
from collections import Counter

ROOT=Path(__file__).resolve().parent
EVIDENCE=ROOT/"evidence"
PINS={
 "v37_dev244_edition_capture.json":"9b949d69c5bd0ffef531c78e9af542b76cb6f2f60248e14e7e2f94eb3ca5be46",
 "v37_dev245_field_screen_g01_g04.json":"bffdda38d03d7ea402a974cf7c47fd6dc2ae2f1b4ce08c9b9ddd89ba3ce7c022",
 "v37_dev246_field_screen_g05_g08.json":"a6a248f2df0522b880a2fdad5d52347e200b6cbd8fba564f325b00ca69564a4f",
 "v37_dev247_field_screen_g09_g12.json":"db71f8e5f7fc63bac5ad94e3eeb292076dac7930dc871aebfaf3519d14c790ea",
 "v37_dev248_field_screen_g13_g16.json":"916a349f2b8ab561bb35633ccab9df53b670a45f77a017cf889a385b2d5a319a",
 "v37_dev249_field_screen_g17_g18.json":"99b59af2cbd11d3c560e127711d2fee728b1967767b41f040c22b1838f2e4277",
}
PROTOCOL="df8a1dc5354e1fb386110d8cb8f01a8c869d017e44717809bc89395ac88e0f51"
SLOTS=[f"G{i:02}" for i in range(1,19)]
PARTITION="method-development/evaluation"
OUT=EVIDENCE/"v37_dev250_field_matrix.json"

def require(ok,msg):
    if not ok: raise ValueError(msg)

def pinned_read(name):
    b=(EVIDENCE/name).read_bytes()
    require(hashlib.sha256(b).hexdigest()==PINS[name],f"{name}: hash mismatch")
    return json.loads(b)

def load_inputs():
    names=list(PINS)
    return pinned_read(names[0]),[pinned_read(n) for n in names[1:]]

def build(editions,batches):
    require(editions.get("partition")==PARTITION,"edition partition")
    require(editions.get("protocol_sha256")==PROTOCOL,"edition protocol")
    require(editions.get("actual_scientific_n")==0 and editions.get("scientific_admission") is False,"edition admission")
    for flag in ("weight_training","external_source_dispatch"):
        require(editions.get(flag) is False,"edition no dispatch/training")
    erows=editions["rows"]
    require([r["slot"] for r in erows]==SLOTS,"edition order")
    require(len({r["selected_url"] for r in erows})==18,"edition URL uniqueness")
    require(len({r["sha256"] for r in erows})==18,"edition hash uniqueness")
    require(len(batches)==5,"batch count")
    rows=[]
    for i,(b,name) in enumerate(zip(batches,list(PINS)[1:])):
        require(b.get("partition")==PARTITION,"scope")
        require(b.get("edition_capture_sha256")==PINS[list(PINS)[0]],"edition pin")
        require(b.get("protocol_sha256")==PROTOCOL,"protocol pin")
        require(b.get("actual_scientific_n")==0,"scientific n")
        require(b.get("external_source_dispatch") is False and b.get("weight_training") is False,"dispatch/training")
        expected=SLOTS[i*4:min(i*4+4,18)]
        require([r["slot"] for r in b["rows"]]==expected,"slot batch order")
        for r in b["rows"]:
            e=erows[len(rows)]
            require(r["source_url"]==e["selected_url"],"source replacement")
            require(r["edition_sha256"]==e["sha256"],"edition substitution")
            require(r["scientific_admission"] is False and r["independence_verified"] is False,"admission or independence escalation")
            if r["raw_match"] is True:
                require("observed_sha256" not in r or r["observed_sha256"]==e["sha256"],"raw hash contradiction")
                require(r.get("main_match") is True if e["media_type"]=="text/html" else r.get("main_match") is None,"main branch")
                match="exact_bytes"
            else:
                require(r["raw_match"] is False and e["media_type"]=="text/html" and r.get("main_match") is True,"raw mismatch not allowed")
                v=r.get("observed_sha256")
                require(isinstance(v,str) and re.fullmatch(r"[a-f0-9]{64}",v) and v!=e["sha256"],"raw variation not recorded")
                match="html_main_match_raw_variation"
            status=r["status"]
            if status.startswith("provisional"):
                category="provisional_reported_count"
                require(type(r.get("reported_count")) is int and r["reported_count"]>=0 and bool(r.get("proposed_label")) and bool(r.get("locator")),"candidate field invalid")
                require(bool(r.get("unit")) and bool(r.get("method")),"candidate unit/method missing")
                require(r.get("period")=="FY2024–25","candidate period")
            elif status.startswith("no_qualifying"):
                category="no_qualifying_detected_table"
                require(r.get("reported_count") is None and r.get("proposed_label") is None,"substitute count")
            elif status=="blocked_conflicting_report_rights":
                category="blocked_rights_conflict"
                require(r["slot"]=="G05" and r.get("reported_count") is None and r.get("proposed_label") is None,"rights conflict boundary")
            else: raise ValueError("unrecognized status")
            rows.append({"slot":r["slot"],"source_url":r["source_url"],"edition_sha256":r["edition_sha256"],"media_type":e["media_type"],"edition_recheck":match,
                "observed_sha256":r.get("observed_sha256",e["sha256"]),"status":status,"category":category,"receipt":name,
                "receipt_sha256":PINS[name],"proposed_label":r.get("proposed_label"),"reported_count":r.get("reported_count"),"unit":r.get("unit"),
                "period":r.get("period"),"locator":r.get("locator") or r.get("rights_locator"),"method":r.get("method"),"publisher_data_lineage":r.get("publisher_data_lineage"),
                "report_rights_status":r.get("report_rights_status",r.get("source_rights")),"visual_table_order_status":"not_independently_verified",
                "metric_owner_and_counting_method_verified":False,"field_rights_verified":False,"upstream_independence_verified":False,"scientific_admission":False})
    require([r["slot"] for r in rows]==SLOTS,"aggregate order")
    counts=dict(Counter(r["category"] for r in rows))
    require(counts=={"provisional_reported_count":8,"no_qualifying_detected_table":9,"blocked_rights_conflict":1},"aggregate statuses")
    matches=dict(Counter(r["edition_recheck"] for r in rows))
    require(matches=={"exact_bytes":13,"html_main_match_raw_variation":5},"edition match totals")
    return {"schema":"e-psi-v37-dev250_field_matrix","partition":PARTITION,"protocol_sha256":PROTOCOL,"pinned_inputs":PINS,
           "rows":rows,"counts":counts,"edition_matches":matches,"actual_scientific_n":0,"scientific_admission":False,"external_source_dispatch":False,"weight_training":False}

def main():
    result=build(*load_inputs())
    with OUT.open("x",encoding="utf-8",newline="\n") as f:
        json.dump(result,f,ensure_ascii=False,indent=2);f.write("\n")
    print("counts",result["counts"],"matches",result["edition_matches"],"sha",hashlib.sha256(OUT.read_bytes()).hexdigest())

if __name__=="__main__":main()
