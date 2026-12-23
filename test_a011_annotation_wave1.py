import unittest
from a011_annotation_wave1 import verify
class A011FirstWave(unittest.TestCase):
    def test_wave_preserved(self):
        d=verify();p=d["per_provider"]
        self.assertEqual((p["qwen"]["observed"],p["qwen"]["qualified"], p["qwen"]["quote_exact_unique"]),(32,31,28))
        self.assertEqual((p["deepseek"]["observed"],p["deepseek"]["qualified"], p["deepseek"]["quote_exact_unique"]),(32,32,29))
        self.assertEqual((p["studio"]["planned"],p["studio"]["observed"],p["studio"]["qualified"]),(32,0,0))
        self.assertEqual((p["qwen"]["narrow_anchor_match"],p["deepseek"]["narrow_anchor_match"]),(10,13))
        self.assertEqual(d["paired"]["qwen:deepseek"]["paired_label_agree"],25)
        self.assertTrue(d["subsequent_wave_not_included"])
        self.assertFalse(d["scientific_acceptance"])
    def test_unqualified_quote_and_explicit_unknown(self):
        d=verify()
        rows={(x["provider"],x["model"],x["label"],x["slot"]):x for x in d["rows"]}
        r=rows["qwen","1.7b","world_marker",2]
        self.assertEqual(r["observation"]["truth"],"C")
        self.assertFalse(r["qualified"])
        self.assertFalse(r["observation"]["quote_exact_unique"])
        for m in ("1.7b","8b"):
            q=rows["qwen",m,"withheld",1];s=rows["deepseek",m,"withheld",1]
            self.assertEqual((q["observation"]["coverage"],q["observation"]["truth"]),("M","NA"))
            self.assertEqual((s["observation"]["coverage"],s["observation"]["truth"]),("P","C"))
            self.assertFalse(q["narrow_anchor_match"]);self.assertTrue(s["narrow_anchor_match"])
