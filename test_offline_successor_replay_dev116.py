import json,unittest
from unittest.mock import patch
import offline_successor_replay_dev116 as m
class TestOfflineSuccessorReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=m.run()
    def test_exact_persisted_bundle(self):
        self.assertEqual(self.d,json.loads((m.ROOT/'evidence/v36_dev116_offline_successor_replay.json').read_bytes()))
    def test_seven_stages_no_double_count(self):
        d=self.d
        self.assertEqual([x['stage'] for x in d['stages']],['ac','b','supplement','source_denominator','eligibility','intake','readiness'])
        self.assertTrue(all(x['replay_equal'] for x in d['stages']))
        self.assertEqual(d['physical_checks']['physical_files_verified'],4)
        self.assertEqual(d['observed']['b_calls']['eligible'],126)
        self.assertEqual(d['observed']['b_calls']['correct'],22)
        self.assertEqual({k:v['eligible'] for k,v in d['observed']['ac_fields'].items()},{'a004':330,'a005':384,'c_live':576,'c_rubric':108})
    def test_controls_preserved_not_new_calls(self):
        d=self.d
        self.assertTrue(d['technical_replay_complete'])
        self.assertEqual(d['controls']['b_ideal_fixture_correct'],126)
        self.assertFalse(d['controls']['ideal_fixture_scientific_acceptance'])
        self.assertTrue(all(v is True for k,v in d['controls'].items() if k not in ('b_ideal_fixture_correct','ideal_fixture_scientific_acceptance')))
        self.assertEqual(d['new_model_calls'],0)
        self.assertFalse(d['readiness']['methodological_readiness_candidate'])
        self.assertIsNone(d['readiness']['trace_route'])
        for k in ('scientific_acceptance','historical_runner_complete','successor_adopted','model_training','calibration_access','holdout_access'):
            self.assertFalse(d[k])
    def test_pin_mismatch_blocks_before_stage(self):
        pins=dict(m.PINS);pins[next(iter(pins))]='0'*64
        with patch.object(m,'PINS',pins),patch.object(m.importlib,'import_module') as stage:
            with self.assertRaisesRegex(ValueError,'pinned input changed'):
                m.run()
            stage.assert_not_called()
    def test_changed_stage_value_and_unexpected_keys_fail(self):
        for new,old,extras in [({'x':1},{'x':2},[]),({'x':1},{'x':1,'z':0},[]),({'x':1,'z':0},{'x':1,'z':0},['z'])]:
            with self.assertRaises(ValueError):m.validate_stage(new,old,extras)
if __name__=='__main__':unittest.main()
