"""Prospective F10 exact odds products and conservative SAFE composition.
Correlated synthetic fixtures only; no dataset or historical scoring changes.
"""
import unittest
from itertools import product
from fractions import Fraction as F
from b_rounding_attainment_dev03 import image
from b_certified_contrast_dev80 import numeric_bounds
from formal.reference_f7_log_bounds import safe
from test_formal_f9_bridge_dev83 import formal_mirror
STEP=F(1,20)

def independent_odds(x):
    return x/(1-x)

def exact_product(vals,weights,targets):
    all_weights=list(weights.values())+[c for _,c in targets]
    scale=next(i for i in range(1,1025) if all((w*i).denominator==1 for w in all_weights))
    minimum=maximum=point=target=F(1)
    attainable=True
    for name,w in weights.items():
        if not w:continue
        p=vals[name]
        ends=[independent_odds(p-STEP/2)**int(w*scale),independent_odds(p+STEP/2)**int(w*scale)]
        minimum*=min(ends);maximum*=max(ends)
        point*=independent_odds(p)**int(w*scale)
        attainable=attainable and int(p/STEP)%2==0
    for base,c in targets:target*=base**int(c*scale)
    return scale,minimum,maximum,target,point,attainable

def model_bounds(a,b,c):
    ratio=a/b
    z=formal_mirror(ratio.numerator,ratio.denominator,24)
    return tuple(v/c for v in z)

class TestFormalF10(unittest.TestCase):
    def test_exact_product_and_range(self):
        count=0;endpoint_count=0
        for a,b,w in product((F(1,10),F(3,20),F(1,2),F(4,5)),(F(1,20),F(1,5),F(9,10)),(F(-1,2),F(1,3),F(0),F(1))):
            vals={'x':a,'y':b};weights={'x':w,'y':F(1,2)}
            targets=[(F(3,2),F(-1,3)),(F(2),F(1,6))]
            s,l,h,t,p,closed=exact_product(vals,weights,targets)
            out=image(vals,weights,targets,step=STEP)
            self.assertEqual((out['scale'],F(out['exp_scaled_lower']),F(out['exp_scaled_upper']),F(out['exp_scaled_target']),F(out['exp_scaled_point'])),(s,l,h,t,p))
            self.assertEqual((out['lower_attained'],out['upper_attained']),(closed,closed))
            self.assertIs(out['closure_contains_target'],l<=t<=h)
            self.assertIs(out['exact_contains_target'],(l<t<h) or (closed and l<=t<=h))
            oracle={'point':model_bounds(p,t,s),'low':model_bounds(l,t,s),'high':model_bounds(h,t,s),'halfwidth':model_bounds(h,l,2*s)}
            self.assertEqual(numeric_bounds(out),oracle)
            count+=1
            for edge in (l,h):
                edge_out=image(vals,weights,[(edge,F(1,s))],step=STEP)
                self.assertTrue(edge_out['closure_contains_target'])
                self.assertIs(edge_out['exact_contains_target'],closed)
                endpoint_count+=1
        print('F10 exact weighted products',count,'metric comparisons',count*4,'endpoint tests',endpoint_count)

    def test_safe_real_outputs(self):
        count=0;boundary=0;unresolved=0
        for p,lr,step,threshold in product((F(1,20),F(1,3),F(1,2),F(4,5)),(F(1,5),F(1),F(33,14),F(5)),(F(1,20),F(1,10)),(F(1,10),F(1,4),F(1,2))):
            result=safe(p,lr,step,threshold)
            if result['boundary']:
                self.assertIs(result['safe'],False)
                self.assertIsNone(result['metrics'])
                boundary+=1
            else:
                possible=[{a<=threshold,b<=threshold} for a,b in result['metrics'].values()]
                all_outcomes={all(x) for x in product(*possible)}
                expectation=next(iter(all_outcomes)) if len(all_outcomes)==1 else None
                self.assertIs(result['safe'],expectation)
                unresolved+=expectation is None
            count+=1
        print('F10 synthetic SAFE cases',count,'boundary',boundary,'unresolved',unresolved)

if __name__=="__main__":unittest.main()
