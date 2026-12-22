import unittest
from a010_local_receipt import *
class A010LocalReceiptTests(unittest.TestCase):
    def setUp(self):
        self.d=strict_json(path("transport_receipt").read_bytes());self.b=strict_json(path("blind_plan").read_bytes())
    def test_transport(self):
        self.assertEqual(sha(path("transport_receipt").read_bytes()),"84c66f5dff17c2458d63bdc77268c3b3eb77cdbfa5b9c856c9cdf6cc709c1315")
        d=transport_validate(self.d);self.assertEqual(d["qualified_transport"],12)
        self.assertEqual({m:sum(r["model"]==m for r in d["rows"]) for m in MODELS},{"1.7b":6,"8b":6})
    def test_blind(self):
        self.assertEqual(sha(path("blind_plan").read_bytes()),"075500682d373c3d5146c6db405153725363941b617ecf027d66a718e4c1b320")
        b=validate_blind(self.d,self.b)
        self.assertEqual(b["planned_votes"],96)
        for provider,x in b["providers"].items():
            f=BASE/f"evidence/{STEM}_{provider}_blind_2026-12-23.txt"
            raw=f.read_bytes()
            pins={"qwen":"92ff9af99561539ec70c9731dea549f5a86723fd197d4848255b1287924c297f","deepseek":"859165fe1a6694ffc8fbb55e5727d94263c007706908b012b8fb281ab032fe1e","studio":"804789192130ef5e40782f44835ee72db3439539a726a2d0a313a5962b66abf5"}
            self.assertEqual(sha(raw),pins[provider])
            self.assertTrue(raw.startswith((RULES+"\n").encode()))
            self.assertEqual(strict_json(raw[len((RULES+"\n").encode()):]),x["rows"])
            self.assertTrue(all(set(r)=={"id","dossier","question","answer","slots"} for r in x["rows"]))
            for r in x["rows"]:
                self.assertNotIn("qwen3-",r["answer"])
if __name__=="__main__":unittest.main()
