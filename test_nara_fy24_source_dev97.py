from unittest import TestCase
from b_runner_dev01 import strict_json,canonical,sha
import nara_fy24_source_dev97 as n
from fractions import Fraction as F

class NARADev97(TestCase):
    def test_exact_frozen_source_candidate(self):
        actual=n.OUT.read_bytes()
        self.assertEqual(sha(actual),"061b833dab9bb3c5fd3471bb4907a2ca0c54da01f800d960d5ee301d3f4f627b")
        self.assertEqual(canonical(n.build()),actual)
        d=strict_json(actual)
        self.assertEqual(d["lineage"]["provisional_family_count"],1)
        self.assertTrue(d["lineage"]["graph_not_exhaustive"])
        for k in ("independence_verified","legal_clearance","human_reference","scientific_admission",
                  "scientific_acceptance","model_training","model_dispatch","holdout_access","calibration_access"):
            self.assertFalse(d[k])
    def test_displayed_arithmetic_without_measure_equivalence(self):
        a=n.arithmetic()
        self.assertEqual(a["displayed_within_measure"]["pages"],
           dict(fy2023_actual_minus_target="-8",fy2024_actual_minus_target="6",actual_cumulative_change="109"))
        self.assertEqual(a["displayed_within_measure"]["partner_objects"]["fy2024_actual_minus_target"],"37")
        self.assertEqual(a["displayed_within_measure"]["custodial_objects"]["fy2024_actual_minus_target"],"-33")
        self.assertEqual(a["fy2024_percentage_target_gap_pp"],5)
        self.assertEqual((a["arithmetic_only_object_sum_2023"],a["pages_2023"]),(214,217))
        self.assertEqual((a["arithmetic_only_object_sum_2024"],a["pages_2024"]),(326,326))
        for k in ("exact_total_decomposition_identified","actual_rounding_convention_identified",
                  "unit_conversion_identified","percentage_denominator_identified"):self.assertFalse(a[k])
        a,b=[tuple(map(F,t)) for t in a["hypothetical_rounding_worlds"]]
        self.assertEqual(tuple(map(round,a)),tuple(map(round,b)))
        self.assertEqual(a[0]+a[1],a[2]);self.assertNotEqual(b[0]+b[1],b[2])
    def test_source_discovery_not_admission(self):
        d=n.build()
        self.assertIn("pending",d["prior_screen"])
        self.assertEqual(d["rejected_discovery"]["source"],"U.S. Mint circulating coin CSV")
        self.assertIn("no original bytes",d["rejected_discovery"]["reason"])
