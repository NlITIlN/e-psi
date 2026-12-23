import unittest
from packet_partial_dev34 import PacketState,summary,checks
class PacketPartialDev34(unittest.TestCase):
    def test_partial_not_unobserved(self):
        d=checks();x=d["example"]
        self.assertEqual((x["recognized_slots"],x["qualified_slot_diagnostic"],x["qualified_slots_final_only"],x["qualified_slots_partial_only"]),(46,46,36,10))
        self.assertEqual((x["response_observed_packets"],x["partial_packets"],x["contract_complete"]),(2,1,1))
        self.assertTrue(d["complete_rows_partial_not_complete_packet"])
    def test_empty_partial_distinguished(self):
        d=summary([PacketState(36,0,0,0,0,"partial"),PacketState(36,0,0,0,0,"unobserved")])
        self.assertEqual(d["response_observed_packets"],1);self.assertEqual(d["partial_packets"],1)
        self.assertIsNone(d["conditional_qualification"])
    def test_wrong_unobserved_rejected(self):
        with self.assertRaises(ValueError):PacketState(36,1,1,1,0,"unobserved")
