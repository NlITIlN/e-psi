import copy, unittest
from source_matrix_dev250 import build,load_inputs

class Dev250Tests(unittest.TestCase):
    def setUp(self): self.e,self.b=load_inputs()
    def test_exact_matrix(self):
        r=build(self.e,self.b)
        self.assertEqual(len(r["rows"]),18)
        self.assertEqual(r["actual_scientific_n"],0)
        self.assertEqual(r["counts"],{"provisional_reported_count":8,"no_qualifying_detected_table":9,"blocked_rights_conflict":1})
        self.assertEqual(r["edition_matches"],{"exact_bytes":13,"html_main_match_raw_variation":5})
        self.assertTrue(all(not x["scientific_admission"] for x in r["rows"]))
    def bad(self,change):
        change(self.e,self.b)
        with self.assertRaises(ValueError):build(self.e,self.b)
    def test_duplicate_slot(self):self.bad(lambda e,b:b[0]["rows"][1].update(slot="G01"))
    def test_missing_batch(self):self.bad(lambda e,b:b.pop())
    def test_source_replacement(self):self.bad(lambda e,b:b[0]["rows"][0].update(source_url="https://invalid.example"))
    def test_edition_change(self):self.bad(lambda e,b:b[0]["rows"][0].update(edition_sha256="a"*64))
    def test_pdf_raw_variation(self):self.bad(lambda e,b:b[0]["rows"][0].update(raw_match=False,main_match=True,observed_sha256="a"*64))
    def test_main_mismatch(self):self.bad(lambda e,b:b[1]["rows"][2].update(main_match=False))
    def test_fake_variation(self):self.bad(lambda e,b:b[1]["rows"][2].update(observed_sha256=b[1]["rows"][2]["edition_sha256"]))
    def test_scientific_admission(self):self.bad(lambda e,b:b[0]["rows"][0].update(scientific_admission=True))
    def test_independence_claim(self):self.bad(lambda e,b:b[0]["rows"][0].update(independence_verified=True))
    def test_substitute_blocked(self):self.bad(lambda e,b:b[1]["rows"][0].update(reported_count=1,proposed_label="count"))
    def test_substitute_no_table(self):self.bad(lambda e,b:b[0]["rows"][1].update(reported_count=1))
    def test_wrong_period(self):self.bad(lambda e,b:b[0]["rows"][0].update(period="academic year"))
    def test_invalid_count(self):self.bad(lambda e,b:b[0]["rows"][0].update(reported_count=True))
    def test_external_dispatch(self):self.bad(lambda e,b:b[0].update(external_source_dispatch=True))
    def test_partition(self):self.bad(lambda e,b:b[0].update(partition="holdout"))
if __name__=="__main__":unittest.main()
