"""Bounded public edition capture. No source body persistence or model dispatch."""
from __future__ import annotations
import hashlib
import html.parser
import json
import re
import sys
import urllib.request
from urllib.parse import urlsplit
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "evidence/v37_dev243_official_report_rights_preflight.json"
OUT = ROOT / "evidence/v37_dev244_edition_capture.json"
INPUT_SHA = "2163a7a9ef1ea741a0d0ddb8e2cf986d1a30a397c48c88a5eecfd7b5476acf19"
PROTOCOL_SHA = "df8a1dc5354e1fb386110d8cb8f01a8c869d017e44717809bc89395ac88e0f51"
CAP = 32 * 1024 * 1024
HOSTS = {"www.gov.uk", "assets.publishing.service.gov.uk"}

def digest(b):
    return hashlib.sha256(b).hexdigest()

def validate_url(url):
    p = urlsplit(url)
    return (p.scheme == "https" and p.netloc in HOSTS and bool(p.path)
            and not p.query and not p.fragment and not p.username and not p.password
            and not any(c in url for c in ("\r", "\n", "\t")))

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

class MainText(html.parser.HTMLParser):
    """Approximate main-element text in DOM order, not a rendered layout."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.inside = False
        self.skip = 0
        self.parts = []
    def handle_starttag(self, tag, attrs):
        if tag == "main":
            self.inside = True
        if self.inside and tag in {"script", "style", "noscript"}:
            self.skip += 1
        if self.inside and not self.skip and tag in {"p","div","section","li","tr","td","th","br","h1","h2","h3","h4","h5","h6"}:
            self.parts.append(" ")
    def handle_endtag(self, tag):
        if tag == "main":
            self.inside = False
        if self.inside and tag in {"script", "style", "noscript"} and self.skip:
            self.skip -= 1
    def handle_data(self, data):
        if self.inside and not self.skip:
            self.parts.append(data)
    def normalized(self):
        return " ".join("".join(self.parts).split())

def notice(text):
    t = " ".join(text.split())
    return {
        "ogl_v3": bool(re.search(r"open government licence\s+v3\.0", t, re.I)),
        "crown": bool(re.search(r"crown copyright", t, re.I)),
        "exceptions": bool(re.search(r"except where otherwise stated", t, re.I)),
        "third_party": bool(re.search(r"third.party copyright", t, re.I)),
    }

def capture(row, opener):
    url = row["selected_url"]
    d = {"slot": row["slot"], "selected_url": url, "scientific_admission": False,
         "independence_verified": False, "operational_metric_verified": False}
    if not validate_url(url):
        d["status"] = "blocked_url"
        return d
    if row["slot"] == "G18":
        d.update(status="carried_forward_pinned", sha256=row["sha256"],
                 bytes=row["byte_count"], pages=row["page_count"],
                 media_type="application/pdf", notice_status="confirmed_report_specific_conditional",
                 notice_page_index=3)
        return d
    try:
        req = urllib.request.Request(url, headers={"User-Agent":"Research edition integrity check/1.0", "Accept-Encoding":"identity"})
        with opener.open(req, timeout=20) as r:
            if r.status != 200 or r.geturl() != url:
                d["status"] = "unexpected_response"
                return d
            media = r.headers.get_content_type()
            if media not in {"application/pdf", "text/html"}:
                d.update(status="blocked_media_type",media_type=media)
                return d
            length = r.headers.get("Content-Length")
            if length and int(length) > CAP:
                d["status"] = "size_limit"
                return d
            b = r.read(CAP + 1)
        if len(b) > CAP:
            d["status"] = "size_limit"
            return d
        if media == "application/pdf":
            if not b.startswith(b"%PDF-"):
                d["status"] = "signature_mismatch"
                return d
        elif not re.search(br"<(?:!doctype\s+html|html\b)", b[:512], re.I):
            d["status"] = "signature_mismatch"
            return d
        d.update(status="pinned", sha256=digest(b), bytes=len(b), media_type=media)
        if media == "application/pdf":
            import pymupdf
            with pymupdf.open(stream=b, filetype="pdf") as doc:
                d["pages"] = len(doc)
                for i in range(min(5,len(doc))):
                    flags = notice(doc[i].get_text())
                    if all(flags.values()):
                        d.update(notice_status="confirmed_report_specific_conditional",notice_page_index=i)
                        break
                else:
                    d["notice_status"] = "unresolved_first_five_pages"
        else:
            parser = MainText()
            parser.feed(b.decode("utf-8", errors="strict"))
            main = parser.normalized()
            d["main_dom_text_sha256"] = digest(main.encode("utf-8")) if main else None
            # The report front matter must precede body; generic footer outside main excluded.
            f = notice(main[:20000])
            d["notice_flags"] = f
            d["notice_status"] = "confirmed_report_specific_conditional" if all(f.values()) else "unresolved_main_front_matter"
        return d
    except Exception as e:
        # No response body or exception message (may embed sensitive URLs).
        d["status"] = "capture_or_parse_error"
        d["error_type"] = type(e).__name__
        return d

def main():
    if OUT.exists():
        raise FileExistsError("Immutable receipt already exists")
    raw = INPUT.read_bytes()
    assert digest(raw) == INPUT_SHA
    assert digest((ROOT/"docs/v37_dev244_frozen_edition_and_field_protocol.md").read_bytes()) == PROTOCOL_SHA
    rows = json.loads(raw)["rows"]
    assert [r["slot"] for r in rows] == [f"G{i:02}" for i in range(1,19)]
    assert len({r["selected_url"] for r in rows}) == 18
    start = datetime.now(timezone.utc).isoformat()
    opener = urllib.request.build_opener(NoRedirect())
    out = []
    for row in rows:
        result = capture(row,opener)
        out.append(result)
        print(row["slot"], result["status"], result.get("notice_status"), flush=True)
    import pymupdf
    receipt = {"schema":"e-psi-v37-dev244_edition_capture","partition":"method-development/evaluation",
               "input_sha256":INPUT_SHA,"protocol_sha256":PROTOCOL_SHA,"start_utc":start,
               "end_utc":datetime.now(timezone.utc).isoformat(),"python_version":sys.version.split()[0],
               "pdf_parser_version":pymupdf.__version__,
               "max_bytes":CAP,"redirects":False,"rows":out,"actual_scientific_n":0,
               "scientific_admission":False,"external_source_dispatch":False,"weight_training":False}
    with OUT.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(receipt,f,ensure_ascii=False,indent=2)
        f.write("\n")
    print("receipt",digest(OUT.read_bytes()),flush=True)

if __name__ == "__main__":
    main()
