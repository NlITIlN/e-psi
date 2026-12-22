import unittest,copy
from a_source_rights_reference import *
class TestRightsLedger(unittest.TestCase):
    def test_inventory(self):
        d=load();s=summary(d);self.assertEqual((s["roots"],s["cases"],s["potential_rights_path"],s["rights_review_or_blocked"],s["train_admitted"]),(14,65,39,26,0))
    def test_unesco_blocked(self):
        r=review("unesco_45com_inscriptions_2023");self.assertFalse(r["eligible_for_train"]);self.assertFalse(r["allow_new_annotation_for_train"]);self.assertEqual(r["status"],"explicit_ai_training_restriction")
    def test_open_sources_not_admitted(self):
        self.assertTrue(review("bls_april_2020_employment_snapshot")["potential_rights_path"]);self.assertFalse(review("bls_april_2020_employment_snapshot")["eligible_for_train"])
    def test_unknown_root_fail_closed(self):
        self.assertFalse(review("new-untested")["eligible_for_train"])
    def test_no_silent_promotion(self):
        d=load();d["roots"][0]["eligible_for_new_training"]=True
        with self.assertRaises(ValueError):validate(d)
    def test_cannot_remove_explicit_restriction(self):
        d=load();next(r for r in d["roots"] if r["root"]=="unesco_45com_inscriptions_2023")["rights_status"]="official_general_reuse_with_conditions"
        with self.assertRaises(ValueError):validate(d)
    def test_no_missing_or_changed_url(self):
        for mutation in (lambda d:d["roots"].pop(),lambda d:d["roots"][0].update(source="https://example.test/")):
            d=load();mutation(d)
            with self.assertRaises(ValueError):validate(d)


    def test_rights_distinct_from_math_replay(self):
        r=review_methodology("unesco_45com_inscriptions_2023")
        self.assertTrue(r["historical_math_replay"]);self.assertTrue(r["external_source_reuse_review"]);self.assertFalse(r["model_training"])
        self.assertTrue(review_methodology("bls_april_2020_employment_snapshot")["historical_math_replay"])
        self.assertFalse(review_methodology("unreviewed")["historical_math_replay"])
