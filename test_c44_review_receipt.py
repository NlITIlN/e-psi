import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT=Path(__file__).parent
REVIEW=ROOT/'evidence/c44_review'
SPEC=importlib.util.spec_from_file_location('c44_review_score',REVIEW/'score_receipt.py')
SCORE=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SCORE)
PACKET=ROOT/'evidence/c44_live/deepseek_c44.txt'
RAW=(REVIEW/'deepseek_final_rendered.jsonl').read_text(encoding='utf-8').splitlines()

class C44ReviewReceiptTest(unittest.TestCase):
    def score(self, lines):
        with tempfile.TemporaryDirectory() as d:
            raw=Path(d)/'raw.jsonl'
            raw.write_text('\n'.join(lines),encoding='utf-8')
            return SCORE.receipt(PACKET,raw)

    def test_locked_deepseek(self):
        r=self.score(RAW)
        self.assertEqual((r['valid'],r['retention_bounds']),(64,[44,44]))
        self.assertEqual(sum(s['literal_quote_unique'] is True for s in r['states']),44)

    def test_locked_qwen(self):
        p=ROOT/'evidence/c44_live/qwen_c44.txt'
        r=SCORE.receipt(p,REVIEW/'qwen_final_rendered.jsonl')
        self.assertEqual((r['valid'],len(r['unparsed']),r['retention_bounds']),(0,64,[0,64]))

    def test_duplicate_slot_never_recovered_by_order(self):
        r=self.score(RAW+[RAW[0]])
        self.assertEqual((r['valid'],r['invalid_reasons']['duplicate slot'],r['retention_bounds']),(63,1,[44,45]))

    def test_unmatched_identifier_becomes_unknown(self):
        row=json.loads(RAW[1]); row['id']='invalid'
        r=self.score([RAW[0],json.dumps(row),*RAW[2:]])
        self.assertEqual((r['valid'],r['retention_bounds']),(63,[43,44]))

    def test_missing_contract(self):
        row=json.loads(RAW[0]); row['quote']='anything'
        r=self.score([json.dumps(row),*RAW[1:]])
        self.assertEqual((r['valid'],r['invalid_reasons']['M contract']),(63,1))

    def test_invented_quote_not_valid(self):
        row=json.loads(RAW[1]); row['quote']='not found anywhere'
        r=self.score([RAW[0],json.dumps(row),*RAW[2:]])
        self.assertEqual((r['valid'],r['invalid_reasons']['P quote not literal']),(63,1))

if __name__=='__main__': unittest.main()