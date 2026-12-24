import unittest
from source_screen_dev175 import *
from seen_cache_dev55 import unknown
from source_screen_dev165 import NO
class StructuralLineage(unittest.TestCase):
    def test_synthetic_series_variants(self):
        for url,root in [
            ('https://www.gov.uk/government/statistics/road-traffic-estimates-in-great-britain-2099',DFT),
            ('https://gov.uk/government/statistics/provisional-road-traffic-estimates-great-britain-july-2098-to-june-2099',DFT),
            ('https://ec.europa.eu/eurostat/databrowser/view/ENV_WASMUN__custom_999999999/default/table?lang=fr',EU),
            ('https://ec.europa.eu/eurostat/databrowser/view/env_wasmun',EU),
            ('https://doi.org/10.2908/ENV_WASMUN',EU),
            ('https://ec.europa.eu/eurostat/databrowser/view/cei_pc031__custom_999999999/default/table',EU)]:
            c=unknown();c['source_urls']=[url]
            self.assertEqual(extend(c,NO),dict(excluded=True,direct_collisions=[],linked_collisions=[root],admitted=False,independence_verified=False))
    def test_negative_controls(self):
        for url in ('https://evil.gov.uk.example/government/statistics/road-traffic-estimates-in-great-britain-2099','https://gov.uk:444/government/statistics/road-traffic-estimates-in-great-britain-2099','https://gov.uk/government/statistics/road-traffic-estimates-in-great-britain-2099x','https://ec.europa.eu/eurostat/databrowser/view/x_env_wasmun','https://ec.europa.eu/eurostat/databrowser/view/env_wasmun_extra','https://ec.europa.eu/eurostat/help/copyright-notice','https://doi.org/10.2908/env_wasmun_extra','https://gov.uk/government/statistics/road-traffic-estimates-in-great-britain-2099/../unrelated'):
            self.assertEqual(structural_roots(url),[])
    def test_direct_and_linked_dedup(self):
        c=unknown();c['source_urls']=['https://ec.europa.eu/eurostat/databrowser/view/env_wasmun']
        p=dict(NO,direct_collisions=[EU],excluded=True)
        self.assertEqual(extend(c,p),p)
        p=dict(NO,direct_collisions=['other'],excluded=True)
        self.assertEqual(extend(c,p)['linked_collisions'],[EU])
    def test_unknown_not_science_and_bad_prior(self):
        self.assertEqual(extend(unknown(),NO),NO)
        with self.assertRaises(ValueError):extend(unknown(),dict(NO,admitted=True))
if __name__=='__main__':unittest.main()
