import json,unittest,copy
from pathlib import Path
from c_rubric_prospective import make,validate,CASES

class TestCRubricProspective(unittest.TestCase):
    def test_blind_payload(self): self.assertTrue(validate(make(42)))
    def test_frozen_packet(self):
        p=json.loads(Path('evidence/v36_c_rubric_prospective_2026-12-22.json').read_bytes()); self.assertTrue(validate(p))
    def test_no_key_in_payload(self):
        p=make(42); row=p['provider_payload']['qwen']['rows'][0]; row['retained']='yes'
        with self.assertRaises(AssertionError): validate(p)
    def test_explicit_partial_supported_distinguished(self):
        self.assertIn(('present','supported','no'),[x[2:5] for x in CASES]); self.assertIn(('present','unresolved','no'),[x[2:5] for x in CASES]); self.assertIn(('absent','not_applicable','no'),[x[2:5] for x in CASES])

if __name__=='__main__': unittest.main()
