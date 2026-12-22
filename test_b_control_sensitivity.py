import unittest
from pathlib import Path
from b_control_sensitivity import analyze
class TestControlSensitivity(unittest.TestCase):
    def test_mean_cancellation(self):
        d=analyze(Path('evidence/v36_b_transfer_2026-12-22.json'))['runs']['8b']['code_chime_v1'];self.assertEqual(d['mean_error'],'0');self.assertEqual(d['spread'],'13/20');self.assertEqual(d['max_abs_error'],'7/20');self.assertFalse(d['all_controls_compatible']);self.assertTrue(all(not v['compatible_with_exact_prior_at_requested_grid'] for v in d['controls'].values()))
    def test_correct_stable_controls_separate(self):
        d=analyze(Path('evidence/v36_b_transfer_2026-12-22.json'))['runs']['1.7b']['code_chime_v1'];self.assertTrue(d['all_controls_compatible']);self.assertEqual(d['spread'],'0')
    def test_off_grid_unknown(self):
        d=analyze(Path('evidence/v36_b_transfer_2026-12-22.json'))['runs']['1.7b']['seal_counts_v1'];self.assertTrue(all(v['compatible_with_exact_prior_at_requested_grid'] is None for v in d['controls'].values()));self.assertFalse(d['all_controls_compatible'])
if __name__=='__main__':unittest.main()
