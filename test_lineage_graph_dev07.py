import unittest
from lineage_graph_dev07 import lineage_components,relation
class GraphTests(unittest.TestCase):
    def test_chain(self):
        n=['A','B','C','D'];e=[('A','B'),('B','C')]
        self.assertEqual(relation('A','B',n,e),'direct')
        self.assertEqual(relation('B','C',n,e),'direct')
        self.assertEqual(relation('A','C',n,e),'transitive_only')
        self.assertEqual(relation('C','A',n,e),'transitive_only')
        self.assertEqual(relation('A','D',n,e),'no_known_path')
        self.assertEqual(relation('A','A',n,e),'same_root')
        self.assertEqual(lineage_components(n,e)[1],{'A':'A','B':'A','C':'A','D':'D'})
    def test_direction_order_and_cycle(self):
        n=['D','C','B','A'];e=[('C','B'),('B','A'),('A','C')]
        self.assertEqual(relation('A','C',n,e),'direct')
        self.assertEqual(lineage_components(n,e)[1],{'A':'A','B':'A','C':'A','D':'D'})
    def test_validate(self):
        for n,e in [(['A','A'],[]),(['A'],[('A','B')]),(['A'],[('A','A')])]:
            with self.assertRaises(ValueError):lineage_components(n,e)
if __name__=="__main__":unittest.main()
