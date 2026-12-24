"""Alternative coordinate-based PDF triage, not a proof of table completeness.

No source body retained. Fixed 9 conditionally licensed PDF report scopes.
A weak word/layout heuristic merely flags pages for human/visual review.
"""
from pathlib import Path
import hashlib,json,re,urllib.request
from datetime import datetime,timezone
from source_capture_dev244 import NoRedirect,validate_url,CAP

ROOT=Path(__file__).resolve().parent
EDI=ROOT/"evidence/v37_dev244_edition_capture.json"
MATRIX=ROOT/"evidence/v37_dev250_field_matrix.json"
EDI_SHA="9b949d69c5bd0ffef531c78e9af542b76cb6f2f60248e14e7e2f94eb3ca5be46"
MATRIX_SHA="db4ae728067bcd2073efc2462eaf7856c86b25a3a275eb57b8703b7096c6f04d"
OUT=ROOT/"evidence/v37_dev252_layout_triage.json"
SCOPES={"G01":(9,48,47),"G06":(6,61,None),"G08":(6,41,None),
        "G09":(5,44,None),"G11":(6,18,17),"G12":(5,38,None),
        "G13":(9,15,14),"G14":(9,28,27),"G18":(5,51,None)}
ACTION=re.compile(r"\b(?:completed|issued|delivered|answered|resolved|closed|processed|handled|registered|certified|inspections?|assessments?|decisions?|investigations?|cases?|licences?|notifications?|applications?|checks?|visits?|queries|requests?|samples?|patents?|forecasts?|warnings?|prosecutions?|valuations?|challenges?|appeals?|clearances?|notices?|calls?)\b",re.I)
INTEGER=re.compile(r"^(?:\d{1,3}(?:,\d{3})+|\d+)$")

def numeric(s):
    t=s.strip("();:")
    if not INTEGER.fullmatch(t):return False
    # Years may be real counts too, so no value-based exclusion.
    return True

def text_rows(words, tolerance=3.0):
    groups=[]
    for w in sorted(words,key=lambda a:((a[1]+a[3])/2,a[0])):
        y=(w[1]+w[3])/2
        if not groups or abs(y-groups[-1][0])>tolerance:
            groups.append([y,[w]])
        else: groups[-1][1].append(w)
    return [sorted(a[1],key=lambda w:w[0]) for a in groups]

def row_flag(row):
    t=" ".join(w[4] for w in row)
    if not ACTION.search(t):return False
    ns=[i for i,w in enumerate(row) if numeric(w[4])]
    if not ns:return False
    # Row text with an action plus an integer separated by a column-like gap,
    # or two integer cells and a gap. Narrative columns can also flag.
    return any(i>0 and row[i][0]-row[i-1][2]>=14 for i in ns) or (
        len(ns)>=2 and any(row[j][0]-row[j-1][2]>=14 for j in range(1,len(row)))
    )

def scan(row,start,stop,control,opener):
    url=row["selected_url"]; assert validate_url(url)
    d={"slot":row["slot"],"source_url":url,"expected_sha256":row["sha256"],
       "range_start_zero_based":start,"range_stop_exclusive":stop,"positive_control_page":control,
       "scientific_admission":False,"flags":[]}
    try:
        req=urllib.request.Request(url,headers={"User-Agent":"Research edition integrity check/1.0","Accept-Encoding":"identity"})
        with opener.open(req,timeout=20) as r:
            assert r.status==200 and r.geturl()==url and r.headers.get_content_type()=="application/pdf"
            b=r.read(CAP+1)
        actual=hashlib.sha256(b).hexdigest();d["observed_sha256"]=actual
        if len(b)>CAP or actual!=row["sha256"] or not b.startswith(b"%PDF-"):
            d["status"]="blocked_edition";return d
        import pymupdf
        with pymupdf.open(stream=b,filetype="pdf") as doc:
            assert stop<=len(doc)
            for i in range(start,stop):
                flagged=sum(row_flag(line) for line in text_rows(doc[i].get_text("words")))
                if flagged:d["flags"].append({"page_index":i,"flagged_rows":flagged})
        d["status"]="triaged_exact_edition"
        d["control_flagged"]=None if control is None else any(x["page_index"]==control for x in d["flags"])
    except Exception as e:
        d["status"]="blocked_or_error";d["error_type"]=type(e).__name__
    return d

def main():
    if OUT.exists():raise FileExistsError("Immutable receipt already exists")
    e=EDI.read_bytes();m=MATRIX.read_bytes()
    assert hashlib.sha256(e).hexdigest()==EDI_SHA and hashlib.sha256(m).hexdigest()==MATRIX_SHA
    rows={r["slot"]:r for r in json.loads(e)["rows"]}
    assert "G05" not in SCOPES and all(rows[k]["media_type"]=="application/pdf" for k in SCOPES)
    start=datetime.now(timezone.utc).isoformat();o=urllib.request.build_opener(NoRedirect())
    out=[]
    for slot,(a,b,c) in SCOPES.items():
        d=scan(rows[slot],a,b,c,o);out.append(d)
        print(slot,d["status"],len(d["flags"]),d.get("control_flagged"),flush=True)
    receipt={"schema":"e-psi-v37-dev252_layout_triage","partition":"method-development/evaluation",
             "edition_sha256":EDI_SHA,"matrix_sha256":MATRIX_SHA,
             "limitations":"Heuristic coordinate rows with action words and integer column-like gaps. Misses wrapped/irregular/graphic tables; flags narrative. Cannot prove absence, first table order, field eligibility or scientific n. Known positive pages explicitly tested.",
             "start_utc":start,"end_utc":datetime.now(timezone.utc).isoformat(),"rows":out,
             "actual_scientific_n":0,"external_source_dispatch":False,"weight_training":False}
    with OUT.open("x",encoding="utf-8",newline="\n") as f:json.dump(receipt,f,indent=2);f.write("\n")
    print("sha",hashlib.sha256(OUT.read_bytes()).hexdigest())

if __name__=="__main__":main()
