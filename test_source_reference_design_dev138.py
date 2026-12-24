import json,unittest
from collections import Counter
from unittest.mock import patch
import source_reference_design_dev138 as m
class TestReferenceDesign(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.d=m.report()
    def test_exact_replay(self):
        self.assertEqual(self.d,json.loads((m.R/'evidence/v36_dev138_reference_draft.json').read_bytes()))
    def test_design_counts(self):
        d=self.d
        self.assertEqual((d['candidate_count'],d['challenge_count'],d['reference_variant_count']),(8,16,48))
        self.assertEqual(set(Counter(x['root'] for x in d['challenge_scopes']).values()),{2})
        self.assertEqual(Counter(x['expected_author_label'] for x in d['local_author_key']),{'faithful':16,'contradiction':16,'unsupported':16})
    def test_key_separation_and_scope(self):
        d=self.d;p=d['local_prompt_only'];k=d['local_author_key']
        self.assertEqual([x['row_id'] for x in p],[x['row_id'] for x in k])
        self.assertTrue(all(set(x)=={'row_id','challenge_id','dossier','statement'} for x in p))
        scopes={x['challenge_id']:x for x in d['challenge_scopes']}
        for row in scopes.values():
            bare={k:v for k,v in row.items() if k!='reference_scope_sha256'}
            self.assertEqual(m.sha(m.canonical(bare)),row['reference_scope_sha256'])
        for row in k:self.assertEqual(row['reference_scope_sha256'],scopes[row['challenge_id']]['reference_scope_sha256'])
        for row in p:self.assertEqual(m.sha(row['dossier'].encode()),scopes[row['challenge_id']]['dossier_sha256'])
        self.assertEqual(m.sha(m.canonical(p)),d['logical_prompt_sha256'])
        self.assertEqual(m.sha(m.canonical(k)),d['logical_key_sha256'])
    def test_numeric_scope_and_no_grants(self):
        d=self.d;self.assertEqual(len(d['numeric_scope_checks']),8)
        for k in ('human_reference','independent_semantic_review','independence_verified','legal_clearance','candidate_dispatch_authorized','scientific_admission','scientific_acceptance','model_training','calibration_access','holdout_access'):self.assertIs(d[k],False)
        self.assertEqual(d['new_model_calls'],0)
    def test_pin_mismatch(self):
        pins=dict(m.PINS);pins[next(iter(pins))]='0'*64
        with patch.object(m,'PINS',pins):
            with self.assertRaisesRegex(ValueError,'reference pin'):m.report()
if __name__=='__main__':unittest.main()
