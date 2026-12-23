# A011 reproducible source-span check

After the source and local model plan were frozen, the separate PDF reader reproduced three actual flattening defects from the exact PDF, without changing any case or answer. All three are on printed page 111: flattened 57,000,000 consists of a 5 marker and 7,000,000 number; 7204,000 and 7240,000 consist of a 7 marker followed by 204,000 and 240,000. The marker has 6.48 pt font versus 10.02 pt number, baseline origin 3.48 pt higher, and contiguous horizontal spans. Flag bit for superscript is not set. A source-specific comparison of both exact spans and true footnotes 5/7 succeeds; a generic heuristic based on whitespace or flag would be inadequate. The reader check is restricted to this SHA-pinned two-page document; no general PDF OCR capability is claimed.

Reproduce from the complete local original with the separately isolated reader, not the phase0 environment:

    ..\pdf-read-env\Scripts\python.exe a011_pdf_span_check.py

The script creates an exclusive new evidence receipt (so use a fresh disposable checkout for regeneration, or import build() for read-only replay). PyMuPDF 2.3 installed separately; no global or phase0 dependency change. Receipt SHA-256 95219a92473bb3859e8f0de7798e1341af192eed7060d93e254399554ffc31e6. Original source and rights boundaries unchanged. No model calls, no scientific admission.
