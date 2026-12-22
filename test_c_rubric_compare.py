import unittest,json
from c_rubric_compare import analyze,parse_receipt,ROOT
class TestCRubricCompare(unittest.TestCase):
    def test_agreement(self):
        d=analyze(); self.assertEqual(d['agreement'],{'coverage':12,'fidelity':9,'retained':11}); self.assertEqual(d['quote_ok'],36);self.assertEqual(d['author_match']['qwen']['retained'],11)
    def test_wrong_quote_not_repaired(self):
        rows=[{'id':'A','answer':'correct answer'}]; r=parse_receipt('A | present | supported | yes | wrong | reason',rows);self.assertFalse(r['A']['quote_valid'])
    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError):parse_receipt('A | absent | not_applicable | no | NONE | reason\nA | absent | not_applicable | no | NONE | reason',[{'id':'A','answer':'x'}])
if __name__=='__main__': unittest.main()
