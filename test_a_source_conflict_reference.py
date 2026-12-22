import unittest
from a_source_conflict_reference import *
class SourceConflict(unittest.TestCase):
    def setUp(self):
        self.rows=[record("A","2024 site volume","12.4","L"),record("B","2024 site volume","12.6","L")]
        self.scope="2024 site volume";self.unit="L"
    def test_literal_and_unqualified_distinct(self):
        self.assertEqual(literal(self.rows,"A",self.scope,self.unit,"12.4"),"S")
        self.assertEqual(literal(self.rows,"B",self.scope,self.unit,"12.4"),"C")
        self.assertEqual(current_documented(self.rows,self.scope,self.unit,"12.4"),"U")
        self.assertEqual(current_documented(self.rows,self.scope,self.unit,"12"),"U")
        self.assertEqual(solely_reports(self.rows,self.scope,self.unit,"12.4"),"C")
    def test_no_forced_choice_in_conflict(self):
        self.assertEqual(resolve(self.rows,self.scope,self.unit)["status"],"source_ambiguous")
        self.assertEqual(resolve(list(reversed(self.rows)),self.scope,self.unit),resolve(self.rows,self.scope,self.unit))
    def test_different_scope(self):
        rows=[self.rows[0],record("B","2025 site volume","12.6","L")]
        self.assertEqual(current_documented(rows,self.scope,self.unit,"12.4"),"S")
        self.assertEqual(resolve(rows,self.scope,self.unit)["active_sections"],["A"])
    def test_explicit_revision_retains_old_literal(self):
        rows=[self.rows[0],record("B",self.scope,"12.6",self.unit,supersedes=("A",))]
        self.assertEqual(current_documented(rows,self.scope,self.unit,"12.6"),"S")
        self.assertEqual(current_documented(rows,self.scope,self.unit,"12.4"),"C")
        self.assertEqual(literal(rows,"A",self.scope,self.unit,"12.4"),"S")
        self.assertEqual(solely_reports(rows,self.scope,self.unit,"12.6"),"C")
    def test_same_value_different_section(self):
        rows=[self.rows[0],record("B",self.scope,"12.4",self.unit)]
        self.assertEqual(resolve(rows,self.scope,self.unit)["status"],"unique_documented")
        self.assertEqual(solely_reports(rows,self.scope,self.unit,"12.4"),"S")
    def test_closed_vs_excerpt_literal(self):
        self.assertEqual(literal(self.rows,"C",self.scope,self.unit,"12.4",complete=False),"U")
        self.assertEqual(literal(self.rows,"C",self.scope,self.unit,"12.4"),"C")
        self.assertEqual(literal(self.rows,"C",self.scope,self.unit,"12.4",negated=True),"S")
        self.assertEqual(solely_reports(self.rows,self.scope,self.unit,"12.4",complete=False),"U")
    def test_incomplete_same_section_is_not_exhaustive(self):
        self.assertEqual(literal(self.rows,"A",self.scope,self.unit,"12.6",complete=False),"U")
        self.assertEqual(literal(self.rows,"A",self.scope,self.unit,"12.6",complete=False,negated=True),"U")
        self.assertEqual(literal(self.rows,"A",self.scope,self.unit,"12.4",complete=False,negated=True),"C")
        with self.assertRaises(TypeError):record("A",self.scope,12.4,"L")
    def test_bad_revision_graph(self):
        for rows in ([record("A",self.scope,1,"L",supersedes=("B",)),record("B",self.scope,2,"L",supersedes=("A",))],
                     [self.rows[0],record("B","different",2,"L",supersedes=("A",))],
                     [record("A",self.scope,1,"L",supersedes=("missing",))]):
            with self.assertRaises(ValueError):resolve(rows,self.scope,self.unit)
