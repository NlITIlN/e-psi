import hashlib,json,unittest
from pathlib import Path
P=Path(__file__).resolve().parent
class Dev206(unittest.TestCase):
    def setUp(self):
        p=P/"evidence/v37_dev206_actual_composed_source_screen.json";self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),"1ec9a4d0342729d73aca8f8b69f0b2068e6fec826a7d9f18b08eb63cecf7240d")
        self.d=json.loads(p.read_bytes());self.by={r["case"]:r for r in self.d["results"]}
    def test_exact_fingerprint_and_cache(self):
        d=self.d
        self.assertEqual(d["before"],d["after"])
        self.assertEqual(d["before"]["tracked"]["head"],"ebb413f938597684868e4dc57b3d6a987745190c")
        self.assertEqual(len(d["stats"]),21)
        self.assertTrue(all(x["computed"]==1 for x in d["stats"].values()))
        self.assertEqual(sum(x["hits"] for x in d["stats"].values()),475)
    def test_actual_scope_and_controls(self):
        self.assertEqual(list(self.by),["S01","S02","O02","O03","I05","unknown_exposure","prior_control","unknown_control"])
        for slot in ("S01","S02","O02","O03","I05"):
            r=self.by[slot]
            self.assertFalse(r["prior"]["excluded"])
            self.assertEqual(r["current"]["direct_collisions"],["dev199_fy2024_slot_"+slot.lower()])
        self.assertEqual(self.by["unknown_exposure"]["current"]["linked_collisions"],["dev199_fy2024_slot_s04"])
        self.assertEqual(self.by["prior_control"]["prior"],self.by["prior_control"]["current"])
        self.assertTrue(self.by["prior_control"]["current"]["excluded"])
        self.assertFalse(self.by["unknown_control"]["current"]["excluded"])
    def test_no_admission(self):
        for r in self.by.values():
            for z in (r["prior"],r["current"]):
                self.assertIs(z["independence_verified"],False);self.assertIs(z["admitted"],False)
        self.assertEqual(self.d["scientific_actual_n"],0)
        for k in ("admitted","independence_verified","model_training","calibration_access","holdout_access"):self.assertIs(self.d[k],False)
if __name__=="__main__":unittest.main()
