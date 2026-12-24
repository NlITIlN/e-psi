"""Independent checks for neutral reviewer claims; not a new scientific gate."""
from fractions import Fraction as F
from itertools import product
def half(x):return sum(map(abs,x),F(0))/2
def sub(a,b):return tuple(x-y for x,y in zip(a,b,strict=True))
def path(seq):return sum((half(sub(b,a)) for a,b in zip(seq,seq[1:])),F(0))/(len(seq)-1)
def image(a,b):return 1-max(0,2*a-1,2*b-1)
def verify():
    enc={}
    for name,A,B in [("one_hot",(F(1),F(0)),(F(0),F(1))),("centered",(F(1),F(-1)),(F(-1),F(1)))]:
        zero=sub(A,A)
        sequences=[[zero,sub(z,A),zero] for z in (A,B)]
        enc[name]=[(sub(s[-1],s[0]),path(s)) for s in sequences]
    assert enc["one_hot"]==[((0,0),0),((0,0),1)] and enc["centered"]==[((0,0),0),((0,0),2)]
    initial=(1,1,1,0);switches=[]
    for final in product((0,1),repeat=4):
        if sum(final)==2:switches.append(sum(x!=y for x,y in zip(initial,final)))
    assert sorted(switches)==[1,1,1,3,3,3]
    # Range over continuous piecewise-linear line: endpoints and unique kink.
    anti=[image(x,F(3,2)-x) for x in (F(3,5),F(3,4),F(4,5))]
    parallel=[image(x,x+F(1,10)) for x in (F(3,5),F(4,5))]
    box=[image(a,b) for a,b in product((F(3,5),F(4,5)),(F(7,10),F(9,10)))]
    assert (min(box),max(box))==(F(1,5),F(3,5))
    assert (min(anti),max(anti))==(F(1,5),F(1,2))
    assert (min(parallel),max(parallel))==(F(1,5),F(3,5))
    # Coverage of a deterministic image is no lower than coverage of original set.
    # Construct equal 95% original coverage but 100% image coverage: true=(1,0),
    # f(x,y)=x; 19 atoms cover truth, twentieth covers another point (1,1).
    truth=(1,0);sets=[{truth}]*19+[{(1,1)}]
    covers=[truth in s for s in sets];img=[truth[0] in {a for a,b in s} for s in sets]
    assert all(not c or i for c,i in zip(covers,img)) and F(sum(covers),20)==F(19,20) and F(sum(img),20)==1
    # Fixed truth demonstration for all four possible truths using same realized set procedure.
    coords=list(product((0,1),repeat=2));procedure=[{(0,0)}]*19+[{(1,1)}]
    cov={str(theta):F(sum(theta in s for s in procedure),20) for theta in coords}
    assert [cov[str(t)] for t in coords]==[F(19,20),0,0,F(1,20)]
    # Equal marginal coverage bounds and necessary/sufficient symmetric lower bound under arbitrary dependence.
    coupled=[]
    for i in range(360,381):
        z=F(i,400);masses=(z,F(19,20)-z,F(19,20)-z,z-F(9,10))
        assert min(masses)>=0 and sum(masses)==1 and masses[0]+masses[1]==masses[0]+masses[2]==F(19,20)
        coupled.append(z)
    assert min(coupled)==F(9,10) and max(coupled)==F(19,20) and F(361,400) in coupled
    assert 2*F(39,40)-1==F(19,20)
    return dict(encoding=enc,switch_counts=sorted(switches),box=(min(box),max(box)),same_projection_narrow=(min(anti),max(anti)),same_projection_sharp=(min(parallel),max(parallel)),joint_coverage_endpoints=(min(coupled),max(coupled)),joint_grid_witnesses=len(coupled),box_coverage=F(sum(covers),20),image_coverage=F(sum(img),20),fixed_truth_coverage=cov,scientific_actual_n=0,historical_ids_closed=0)
if __name__=="__main__":print(verify())
