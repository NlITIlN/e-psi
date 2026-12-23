import copy,unittest
from b_runner_dev01 import canonical
from episode_card_dev27 import digest
from episode_card_dev51 import build,validate
def sample():
    p=dict(episode_id='fixture-1',scope='method-development/evaluation',basis='Packet census',alternative='Missing response is not a negative label',next_check='Resolve missing packet',
      packets=[dict(packet_id=i,planned=2,source_id='receipt-'+i) for i in ('a','b','c')])
    recs=[dict(packet_id='a',observed=2,structural=2,qualified=2,errors=0,state='final'),dict(packet_id='b',observed=2,structural=2,qualified=2,errors=0,state='partial')]
    sources={};obs=[]
    for r in recs:
        i='receipt-'+r['packet_id'];q=canonical(r).decode();text='Prefix é\n'+q+'\nSuffix';sources[i]=text
        obs.append(dict(r,quote=dict(source_id=i,sha256=digest(text),start=text.index(q),end=text.index(q)+len(q),quote=q)))
    return p,sources,obs
class EpisodeTests(unittest.TestCase):
    def test_exact_counts(self):
        p,s,o=sample();c=build(p,s,o);self.assertTrue(validate(c,p,s,o))
        self.assertEqual(c['components']['received_coverage']['value'],'2/3')
        self.assertEqual(c['components']['qualified_planned']['value'],'2/3')
        self.assertEqual(c['components']['qualified_given_received']['value'],'1')
        self.assertEqual(c['components']['packet_gated_planned']['value'],'1/3')
        self.assertEqual(c['components']['qualified_planned']['unobserved_packet_ids'],['c'])
        self.assertIsNone(c['scientific_score'])
    def test_no_received(self):
        p,s,_=sample();c=build(p,{},[])
        self.assertEqual(c['components']['qualified_planned']['value'],'0')
        self.assertEqual(c['components']['qualified_given_received']['state'],'undefined')
        self.assertIsNone(c['components']['qualified_given_received']['value'])
    def test_wrong_packet_quote(self):
        p,s,o=sample();o[1]['quote']=o[0]['quote']
        with self.assertRaises(ValueError):build(p,s,o)
    def test_tampered_counts(self):
        p,s,o=sample();o[0]['qualified']=1
        with self.assertRaises(ValueError):build(p,s,o)
    def test_duplicate(self):
        p,s,o=sample()
        with self.assertRaises(ValueError):build(p,s,o+[o[0]])
    def test_hash_and_codepoint(self):
        p,s,o=sample();o[0]['quote']['start']+=1
        with self.assertRaises(ValueError):build(p,s,o)
    def test_card_cannot_promote(self):
        p,s,o=sample();c=build(p,s,o);c['route']='operational'
        with self.assertRaises(ValueError):validate(c,p,s,o)
    def test_card_cannot_relabel_missing(self):
        p,s,o=sample();c=build(p,s,o);c['raw_lineage'][-1]['state']='final'
        with self.assertRaises(ValueError):validate(c,p,s,o)
if __name__=='__main__':unittest.main()
