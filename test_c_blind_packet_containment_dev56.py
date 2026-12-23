import copy,unittest
import c_blind_packet_containment_dev56 as d
from eval_exclusion_reference import digest
from seen_cache_dev55 import unknown
from b_runner_dev01 import strict_json
class CompletePacketTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.known=d.packets()
    def test_all_normalized_whole_and_wrappers(self):
        for path,roots,packet in self.known:
            with self.subTest(path=path):
                ws=' \t\r\n '.join(packet.split())
                fullwidth=''.join(chr(ord(c)+0xfee0) if 'A'<=c<='Z' or 'a'<=c<='z' else c for c in packet)
                for text in (packet,ws,fullwidth,packet.casefold(),d.PREFIX+packet,packet+d.SUFFIX,d.PREFIX+packet+d.SUFFIX):
                    c=unknown();c['source_text']=text
                    self.assertEqual(d.contained(c,self.known)[path],dict(roots=list(roots),fields=['source_text']))
                for text in (d.PREFIX+packet,packet+d.SUFFIX,d.PREFIX+packet+d.SUFFIX):self.assertNotEqual(digest(packet),digest(text))
    def test_partial_and_token_boundary_not_complete(self):
        for path,roots,packet in self.known:
            c=unknown();c['source_text']=' '.join(packet.split()[1:-1]);self.assertNotIn(path,d.contained(c,self.known))
        self.assertFalse(d.complete_match('prefixabc suffix','abc'));self.assertFalse(d.complete_match('abcpostfix suffix','abc'))
    def test_both_fields_and_no_admission(self):
        c=unknown();path,roots,packet=self.known[0];c['template_skeleton']=d.PREFIX+packet;c['source_text']=packet+d.SUFFIX
        old=dict(excluded=True,direct_collisions=['older_root'],linked_collisions=list(roots),independence_verified=False,admitted=False)
        z,m=d.compose(c,old,self.known);self.assertEqual(m[path]['fields'],['source_text','template_skeleton']);self.assertEqual(set(z['direct_collisions']),{'older_root'}|set(roots));self.assertEqual(z['linked_collisions'],[]);self.assertFalse(z['admitted']);self.assertFalse(z['independence_verified'])
    def test_unknown_not_admitted(self):
        old=dict(excluded=False,direct_collisions=[],linked_collisions=[],independence_verified=False,admitted=False)
        z,m=d.compose(unknown(),old,self.known);self.assertEqual(m,{});self.assertEqual(z,old)
    def test_fail_closed(self):
        c=unknown();c['lineage_reviewed']=False
        with self.assertRaises(ValueError):d.contained(c,self.known)
        old=dict(excluded=False,direct_collisions=[],linked_collisions=[],independence_verified=False,admitted=True)
        with self.assertRaises(ValueError):d.compose(unknown(),old,self.known)
    @unittest.skipUnless(d.OUT.exists(),'actual uncached representative pending')
    def test_actual(self):
        x=strict_json(d.OUT.read_bytes());z,m=d.compose(d.candidate(),x['old'],self.known)
        self.assertEqual(x['before'],x['after']);self.assertEqual(x['new'],z);self.assertEqual(x['matches'],m);self.assertFalse(x['old']['excluded']);self.assertTrue(z['excluded']);self.assertFalse(z['admitted'])
if __name__=='__main__':unittest.main()
