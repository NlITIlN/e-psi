import unittest,json
from pathlib import Path
from b_runner_dev01 import sha
from a011_pdf_span_check import PIN,EXPECTED
class PDFSpanReceiptTests(unittest.TestCase):
    def test_pinned_geom_receipt(self):
        raw=(Path(__file__).parent/'evidence/v36_a011_pdf_span_check_2026-12-23.json').read_bytes()
        self.assertEqual(sha(raw),'95219a92473bb3859e8f0de7798e1341af192eed7060d93e254399554ffc31e6')
        x=json.loads(raw);self.assertEqual(x['source_sha256'],PIN)
        self.assertEqual(tuple((r['marker'],r['number']) for r in x['verified_span_pairs']),EXPECTED)
        self.assertTrue(x['footnote_5_and_7_matched'])
        for r in x['verified_span_pairs']:
            a,b=r['spans'];self.assertLess(a['font_pt'],b['font_pt']*.75)
            self.assertLess(a['origin'][1],b['origin'][1]);self.assertEqual(a['flags']&1,0)
        self.assertFalse(x['generic_pdf_parse_claimed']);self.assertFalse(x['scientific_acceptance'])
if __name__=='__main__':unittest.main()
