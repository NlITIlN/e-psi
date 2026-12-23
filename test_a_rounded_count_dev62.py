from fractions import Fraction as F
import unittest,math
from a_rounded_count_dev62 import inverse_count
from a009_denominator_reference import nearest_integer_count_interval

def oracle(n,i,D,ties):
    # Independent enumerate exact forward quantization, rather than invert inequalities.
    ans=[]
    for k in range(n+1):
        scaled=F(k*D,n)
        if ties=="even":ok=round(scaled)==i
        elif ties=="up":ok=math.floor(scaled+F(1,2))==i
        else:ok=abs(scaled-i)<=F(1,2)
        if ok:ans.append(k)
    return ans
class TestRoundedCount(unittest.TestCase):
    def test_examples(self):
        ans=inverse_count(1000,".87",".01","even");self.assertEqual((ans["first"],ans["last"],ans["count"]),(866,874,9))
        ans=inverse_count(1000,".87",".01","up");self.assertEqual((ans["first"],ans["last"],ans["count"]),(865,874,10))
        ans=inverse_count(1000,".87",".01","unknown");self.assertEqual((ans["first"],ans["last"],ans["count"]),(865,875,11))
        ans=inverse_count(7,".86",".01","even");self.assertEqual((ans["first"],ans["last"],ans["identification"]),(6,6,"unique"))
        ans=inverse_count(7,".87",".01","even");self.assertEqual((ans["count"],ans["identification"]),(0,"impossible"))
        ans=inverse_count(1030,".8738",".0001","even");self.assertEqual((ans["first"],ans["last"],ans["count"]),(900,900,1))
    def test_exhaustive_forward(self):
        for n in range(1,51):
            for D in (2,10,20,100):
                for i in range(D+1):
                    for ties in ("even","up","unknown"):
                        result=inverse_count(n,F(i,D),F(1,D),ties)
                        truth=oracle(n,i,D,ties)
                        actual=list(range(result["first"],result["last"]+1)) if result["count"] else []
                        self.assertEqual(actual,truth,(n,i,D,ties))
    def test_closure_matches_old(self):
        for n in (1,7,10,1000,12345):
            for D in (10,20,100):
                for i in range(1,D):
                    a=nearest_integer_count_interval(n,F(i,D),F(1,D));b=inverse_count(n,F(i,D),F(1,D),"unknown")
                    self.assertEqual(b["count"],max(0,a["hi"]-a["lo"]+1))
                    if b["count"]:self.assertEqual((b["first"],b["last"]),(a["lo"],a["hi"]))
    def test_endpoints(self):
        self.assertEqual(inverse_count(1000,"0",".01","even")["first"],0)
        self.assertEqual(inverse_count(1000,"1",".01","even")["last"],1000)
        self.assertEqual(inverse_count(1000,"0",".01","even")["last"],5)
        self.assertEqual(inverse_count(1000,"1",".01","up")["first"],995)
    def test_exact_input(self):
        for args in [(0,".5",".1","even"),(True,".5",".1","even"),(10,.5,".1","even"),(10,".55",".1","even"),(10,".6",".3","even"),(10,"1.1",".1","even"),(10,".5",".1",None)]:
            with self.assertRaises((ValueError,TypeError)):inverse_count(*args)
    def test_large_without_enumeration(self):
        d=inverse_count(10**12,".5",".01","even")
        self.assertEqual((d["first"],d["last"]),(495000000000,505000000000))
        self.assertEqual(d["count"],10000000001)
if __name__=="__main__":unittest.main()