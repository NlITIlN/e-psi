import unittest
from packet_contract_dev29 import Packet,summarize,checks
class PacketContractDev29(unittest.TestCase):
    def test_strict_separate_from_packet(self):
        x=checks()['example']
        self.assertEqual((x['qualified_slots'],x['packet_gated_slots'],x['contract_complete']),(73,72,2))
        self.assertEqual(x['raw_qualified_fraction'],'73/108');self.assertEqual(x['packet_gated_fraction'],'2/3')
        self.assertIsNone(x['scientific_score'])
    def test_semantically_unqualified_not_transport_missing(self):
        x=summarize([Packet(5,5,5,4,0)])
        self.assertEqual((x['structural_complete'],x['contract_complete'],x['observed_slots'],x['qualified_slots']),(1,0,5,4))
    def test_absence_is_not_bad_quality(self):
        x=summarize([Packet(3,0,0,0,0,False)])
        self.assertEqual(x['final_packets'],0);self.assertIsNone(x['qualified_given_observed'])
        with self.assertRaises(ValueError):Packet(3,1,1,1,0,False)
        with self.assertRaises(ValueError):Packet(3,4,2,1,0)
