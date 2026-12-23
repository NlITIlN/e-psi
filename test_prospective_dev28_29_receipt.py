import json,unittest
from pathlib import Path
from eligibility_dev28 import checks as eligibility
from packet_contract_dev29 import checks as packet
class Dev2829Receipt(unittest.TestCase):
    def test_receipt_reproducibility(self):
        base=Path(__file__).parent
        p=base/'evidence/v36_prospective_dev28_29_2026-12-23.json'
        if not p.exists():p=base/p.name # isolated draft verification
        d=json.loads(p.read_bytes())
        self.assertEqual(d,dict(schema='prospective_f0_eligibility_and_packet_integrity_v1',
            eligibility=eligibility(),packet=packet(),scientific_acceptance=False,
            model_training=False,historical_results_changed=False))
