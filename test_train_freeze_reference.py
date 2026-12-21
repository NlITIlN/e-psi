import unittest

from a_pilot_reference import CLASSES
from train_freeze_reference import dispatch_train_fixture, freeze_train_fixture, reconcile_fixture


class TrainFreezeReference(unittest.TestCase):
    def setUp(self):
        self.families = [('a', 'r_a', 'train'), ('b', 'r_b', 'calibration'),
                         ('c', 'r_c', 'holdout')]
        self.cases = [('t_Z1', 'a', 'Probe the train record.'),
                      ('t_Z0', 'a', 'Probe the train record again.'),
                      ('x', 'b', 'Calibration neutral.')]
        self.cases.extend((f'h{i}', 'c', f'Control {i}') for i in range(4))
        self.keys = [('t_Z1', CLASSES[0]), ('t_Z0', CLASSES[1]), ('x', CLASSES[0])]
        self.keys.extend((f'h{i}', v) for i, v in enumerate(CLASSES))
        self.provenance = [('a', 's1', 'g1'), ('b', 's2', 'g2'), ('c', 's3', 'g3')]

    def lock(self, provenance=None):
        return freeze_train_fixture('fixture', self.families, self.cases, self.keys,
                                    self.provenance if provenance is None else provenance)

    def test_declared_generator_template_crossing_rejected(self):
        with self.assertRaisesRegex(ValueError, 'crosses'):
            self.lock(self.provenance[:2] + [('c', 's3', 'g1')])

    def test_declared_source_crossing_rejected(self):
        with self.assertRaisesRegex(ValueError, 'crosses'):
            self.lock(self.provenance[:2] + [('c', 's1', 'g3')])

    def test_missing_provenance_rejected(self):
        with self.assertRaisesRegex(ValueError, 'missing'):
            self.lock(self.provenance[:2])

    def test_changed_provenance_rejected_after_freeze(self):
        with self.assertRaisesRegex(ValueError, 'frozen fixture'):
            dispatch_train_fixture(self.lock(), self.families, self.cases, self.keys,
                                   self.provenance[:2] + [('c', 's4', 'g4')])

    def test_projected_payload_blinds_raw_identity_and_ignores_response_order(self):
        wanted = {'t_Z1': 'same text', 't_Z0': 'same text'}
        for _ in range(2):
            public, private = dispatch_train_fixture(self.lock(), self.families, self.cases,
                                                     self.keys, self.provenance)
            self.assertEqual(len(public), 2)
            for row in public:
                self.assertEqual(set(row), {'dispatch_id', 'prompt'})
                self.assertRegex(row['dispatch_id'], r'^[0-9a-f]{32}$')
                self.assertIn(row['dispatch_id'], private)
                self.assertNotIn('_Z', str(row))
            outcome = reconcile_fixture(private, [(r['dispatch_id'], 'same text')
                                                   for r in reversed(public)])
            self.assertEqual(outcome, {'status':'complete', 'responses':wanted, 'not_observed':()})

    def test_missing_returns_remain_explicit_and_unexpected_returns_rejected(self):
        private = {'send01':'c1', 'send02':'c2'}
        self.assertEqual(reconcile_fixture(private, [('send01', None)])['not_observed'], ('c2',))
        self.assertEqual(reconcile_fixture(private, [('send01', None)])['status'], 'incomplete')
        for responses in [[('foreign', None)], [('send01', None), ('send01', None)]]:
            with self.assertRaisesRegex(ValueError, 'dispatch identity'):
                reconcile_fixture(private, responses)
