import json,unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch
import phase0_trace_dev114 as m
class TestProspectiveTrace(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report=m.validate_and_report()
    def test_exact_persisted_replay(self):
        self.assertEqual(self.report,json.loads((m.ROOT/'evidence/v36_dev114_prospective_trace.json').read_bytes()))
    def test_counts_and_coverage(self):
        rows=self.report['rows']
        self.assertEqual(len(rows),14)
        self.assertEqual(len({r['requirement'] for r in rows}),14)
        actual={t for r in rows for t in r['formal_theorems']}
        self.assertEqual(len(actual),410)
        self.assertEqual(sum(r['formal_memberships'] for r in rows),592)
        self.assertEqual(sum(self.report['formal']['bridge_counts'].values()),410)
        self.assertEqual(self.report['formal']['source_file_count'],22)
        for r in rows:
            self.assertEqual(len(set(r['formal_theorems'])),r['formal_memberships'])
            self.assertEqual(sum(r['formal_bridge_counts'].values()),r['formal_memberships'])
    def test_tampered_formal_source_fails(self):
        orig=m.sha
        first=next(iter(self.report['formal']['source_files']))
        def tampered(path):
            return '0'*64 if path==first else orig(path)
        with patch.object(m,'sha',side_effect=tampered):
            with self.assertRaises(AssertionError):
                m.validate_and_report()
    def test_historical_gap_and_no_adoption(self):
        d=self.report
        self.assertEqual(len(d['historical_unmapped_ids']),12)
        for k in ('historical_runner_complete','successor_adopted','independent_trace_review_complete','scientific_admission','scientific_acceptance','model_training','calibration_access','holdout_access'):
            self.assertFalse(d[k])
        self.assertTrue(all(not r['adopted'] and not r['scientific_pass'] and r['remaining'] for r in d['rows']))
        self.assertEqual((d['regression']['tests'],d['regression']['passed'],d['regression']['skipped'],d['regression']['exit_code']),(1072,1071,1,0))
if __name__=='__main__':unittest.main()
