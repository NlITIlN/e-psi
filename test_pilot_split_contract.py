import unittest

from a_pilot_reference import CLASSES, UNKNOWN
from pilot_split_contract import freeze_split, model_inputs, score_holdout


class TestPilotSplitContract(unittest.TestCase):
    def setUp(self):
        self.families = [("training", "rt", "train"), ("cal", "rc", "calibration"),
                         ("h1", "rh", "holdout"), ("h2", "rh", "holdout")]
        self.cases = [("t", "training", "Training only"), ("c", "cal", "Calibration only")]
        self.cases += [(f"h{i}", "h1" if i < 2 else "h2", f"Probe {i}")
                       for i in range(len(CLASSES))]
        self.keys = [("t", CLASSES[0]), ("c", CLASSES[0])]
        self.keys += [(f"h{i}", label) for i, label in enumerate(CLASSES)]
        self.manifest = freeze_split("fixture", self.families, self.cases, self.keys)

    def test_siblings_crossing_split_rejected(self):
        self.families[0] = ("training", "rh", "train")
        with self.assertRaisesRegex(ValueError, "root crosses"):
            freeze_split("fixture", self.families, self.cases, self.keys)

    def test_exact_prompt_copy_crossing_split_rejected(self):
        self.cases[0] = ("t", "training", " Probe   0 ")
        with self.assertRaisesRegex(ValueError, "prompt crosses"):
            freeze_split("fixture", self.families, self.cases, self.keys)

    def test_no_keys_or_lineage_in_model_projection(self):
        self.assertEqual(model_inputs(self.manifest, reversed(self.families),
                                      reversed(self.cases), reversed(self.keys), split="holdout"),
                         tuple({"case_id": f"h{i}", "prompt": f"Probe {i}"}
                               for i in range(len(CLASSES))))

    def test_plan_and_key_changes_rejected(self):
        changed_cases = self.cases.copy()
        changed_cases[-1] = (changed_cases[-1][0], changed_cases[-1][1], "Different")
        changed_keys = self.keys[:2] + [
            (f"h{i}", CLASSES[(i + 1) % len(CLASSES)]) for i in range(len(CLASSES))]
        for cases, keys in [(changed_cases, self.keys), (self.cases, changed_keys)]:
            with self.subTest(cases=cases):
                with self.assertRaisesRegex(ValueError, "frozen split"):
                    model_inputs(self.manifest, self.families, cases, keys, split="holdout")

    def test_missing_extra_or_repeat_keys_rejected(self):
        for keys in [self.keys[:-1], self.keys + [("unplanned", CLASSES[0])],
                     self.keys + [self.keys[-1]]]:
            with self.subTest(keys=keys):
                with self.assertRaisesRegex(ValueError, "private key|key identity"):
                    freeze_split("fixture", self.families, self.cases, keys)

    def test_siblings_do_not_add_observations_per_class(self):
        with self.assertRaisesRegex(ValueError, "duplicate case/class"):
            freeze_split("fixture", self.families, self.cases + [("x", "h2", "Extra probe")],
                         self.keys + [("x", CLASSES[0])])

    def test_partial_holdout_not_scored_and_extra_split_rejected(self):
        self.assertEqual(score_holdout(self.manifest, self.families, self.cases, self.keys,
                                       self.keys[2:-1], finalized=True), {"decision": "incomplete"})
        with self.assertRaisesRegex(ValueError, "verdict identity"):
            score_holdout(self.manifest, self.families, self.cases, self.keys, self.keys,
                          finalized=True)

    def test_unknown_is_a_row_not_a_missing_verdict(self):
        verdicts = self.keys[2:-1] + [(self.keys[-1][0], UNKNOWN)]
        result = score_holdout(self.manifest, self.families, self.cases, self.keys,
                               verdicts, finalized=True)
        self.assertNotEqual(result.get("decision"), "incomplete")
