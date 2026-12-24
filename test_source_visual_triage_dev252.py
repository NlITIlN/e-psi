import unittest
from source_visual_triage_dev252 import numeric,text_rows,row_flag,SCOPES

def w(x,y,t):return (x,y,x+len(t)*4,y+10,t,0,0,0)
class Dev252Tests(unittest.TestCase):
 def test_numbers(self):
  self.assertTrue(numeric("6,471"));self.assertTrue(numeric("2024"));self.assertFalse(numeric("85%"));self.assertFalse(numeric("1.2"));self.assertFalse(numeric("~100"))
 def test_rows(self):
  self.assertEqual(len(text_rows([w(10,10,"calls"),w(100,11,"123"),w(10,40,"other")])),2)
 def test_column_flag(self):
  self.assertTrue(row_flag([w(10,10,"Calls"),w(35,10,"answered"),w(130,10,"594,110")]))
 def test_prose_not_column(self):
  self.assertFalse(row_flag([w(10,10,"Calls"),w(31,10,"answered"),w(65,10,"123")]))
 def test_no_action(self):self.assertFalse(row_flag([w(10,10,"Budget"),w(140,10,"543")]))
 def test_scope(self):self.assertNotIn("G05",SCOPES);self.assertEqual(len(SCOPES),9)
if __name__=="__main__":unittest.main()
