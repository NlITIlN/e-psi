import unittest,json
from a015_gap_atomic_candidate import build,create_packets
from a015_gap_atomic_reference import analyze
class A015GapAtomicReference(unittest.TestCase):
    def test_empty_not_agreement(self):
        r=analyze({});self.assertEqual(r['fully_qualified'],0)
        self.assertEqual(r['unanimous_coverage_truth'],0)
    def test_strict_enums(self):
        p=create_packets(build())['qwen'];ident=next(k for k,v in p['private_map'].items() if v=='r1')
        text=json.dumps(dict(id=ident,slot=1,coverage='P',truth='S',quote='The register does not print the gap.',fidelity='D'))
        r=analyze({'qwen':text});self.assertEqual(r['per_provider']['qwen']['observed'],1)
        self.assertEqual(r['per_provider']['qwen']['qualified'],0)
        text=text.replace('"D"','"F"');r=analyze({'qwen':text})
        self.assertEqual(r['per_provider']['qwen']['qualified'],1)
        self.assertEqual(r['per_provider']['qwen']['author_match'],1)