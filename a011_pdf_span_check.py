"""Source-specific PDF span check; run in separate PDF reader env, not phase0-env."""
from pathlib import Path
import hashlib,json
BASE=Path(__file__).parent
ORIGINAL=BASE.parent/"usgs_mcs2025_lithium_candidate.pdf"
PIN="7ec5654133aa5ef64fcfd6d4d23ac64a58f06f51bf1231576ebd8f595ad9257b"
EXPECTED=(("5","7,000,000"),("7","204,000"),("7","240,000"))
def build(file=ORIGINAL):
    import pymupdf
    raw=Path(file).read_bytes()
    if len(raw)!=746901 or hashlib.sha256(raw).hexdigest()!=PIN:raise ValueError("wrong original PDF")
    if pymupdf.__version__!="2.3":raise ValueError("separate reader version changed")
    with pymupdf.open(file) as document:
        if len(document)!=2 or document.metadata["author"]!="U.S. Geological Survey":raise ValueError("document identity")
        page=document[1]
        lines=[l["spans"] for b in page.get_text("dict")["blocks"] for l in b.get("lines",[])]
        results=[]
        for marker,number in EXPECTED:
            flat=marker+number
            matches=[s for s in lines if "".join(x["text"] for x in s).strip()==flat]
            if len(matches)!=1:raise ValueError("ambiguous flattened span "+flat)
            spans=matches[0]
            if len(spans)!=2 or tuple(s["text"].strip() for s in spans)!=(marker,number):raise ValueError("separate span boundary")
            a,b=spans
            if not (a["size"] < b["size"]*.75 and a["origin"][1] < b["origin"][1] and abs(a["bbox"][2]-b["bbox"][0])<0.1):
                raise ValueError("superscript geometry")
            if a["flags"]&1:raise ValueError("historical marker flag differs")
            results.append(dict(flattened=flat,marker=marker,number=number,
                spans=[dict(text=s["text"].strip(),font_pt=round(s["size"],3),flags=s["flags"],
                    origin=[round(v,3) for v in s["origin"]],bbox=[round(v,3) for v in s["bbox"]]) for s in spans]))
        lines_text=["".join(s["text"] for s in l).strip() for l in lines]
        if sum(x.startswith("5For Australia,") and "4.8 million tons" in x for x in lines_text)!=1:raise ValueError("footnote 5")
        if sum(x.startswith("7Excludes U.S. production.") for x in lines_text)!=1:raise ValueError("footnote 7")
        return dict(schema="a011_pdf_span_source_check_v1",source_sha256=PIN,source_bytes=len(raw),reader_version=pymupdf.__version__,
                    printed_page=111,verified_span_pairs=results,footnote_5_and_7_matched=True,
                    generic_pdf_parse_claimed=False,model_training=False,scientific_acceptance=False,model_calls=0)
if __name__=="__main__":
    d=build()
    with (BASE/"evidence/v36_a011_pdf_span_check_2026-12-23.json").open("x",encoding="utf-8",newline="\n") as f:
        json.dump(d,f,indent=2,allow_nan=False);f.write("\n")
    print(json.dumps(d,ensure_ascii=True))