"""Independent checks of Dev27 review claims, with exact source-byte witness."""
from fractions import Fraction as F
from hashlib import sha256
import unicodedata

def verify_raw_span(raw,raw_sha,start,end,quote):
    if type(raw) is not bytes or sha256(raw).hexdigest()!=raw_sha:raise ValueError("raw byte hash")
    # UTF-8 strict, including BOM if present; never silently normalize.
    try:s=raw.decode('utf-8',errors='strict')
    except UnicodeDecodeError as e:raise ValueError("UTF8 decoding") from e
    if type(start) is not int or type(end) is not int or not 0<=start<end<=len(s):raise ValueError("Unicode offsets")
    if type(quote) is not str or s[start:end]!=quote:raise ValueError("source slice")
    return True

def conditional_independence_fixture():
    # Conditional event probabilities 1/5 under Y=0, 1 under Y=1.
    # A and B independent conditional on either class, equal prevalence.
    q=F(1,2);a0=F(1,5);a1=F(1)
    p=q*a0+q*a1;j=q*a0*a0+q*a1*a1
    union=p+p-j
    noisy=1-(1-p)**2
    assert (p,j,union,noisy)==(F(3,5),F(13,25),F(17,25),F(21,25))
    return dict(marginals=str(p),true_joint=str(j),true_union=str(union),marginal_noisy_or=str(noisy),conditional_independence_both_classes=True)

def refusal_fixture():
    # Conditional categories A/B exclude refusals. Positive-weight all-refusal
    # stratum is undefined. Calling refusal B silently changes outcome space.
    wrong_p=(F(1,2),F(1,2));base=(F(1,2),F(1,2))
    wrong_tv=sum(abs(x-y) for x,y in zip(wrong_p,base))/2
    return dict(conditional_mixture=None,incorrect_refusal_as_B_tv=str(wrong_tv),
        fixed_refusal_rate='1/2',raw_planned_refusal_rate='1/10')

def checks():
    # Same text after BOM stripping does not prove same raw file.
    raw=b'\xef\xbb\xbf12 L'
    plain=raw.decode('utf-8-sig')
    assert plain=='12 L' and sha256(raw).hexdigest()!=sha256(plain.encode()).hexdigest()
    assert verify_raw_span(raw,sha256(raw).hexdigest(),1,5,plain)
    original='e\u0301 12 L';normalize=unicodedata.normalize('NFC',original)
    assert original.index('12 L')==3 and normalize.index('12 L')==2
    assert original.encode()!=normalize.encode()
    assert verify_raw_span(original.encode(),sha256(original.encode()).hexdigest(),3,7,'12 L')
    # Exact disjoint failure events for simultaneous coverage: 20 equiprobable states,
    # each failure occurs on a different state. Coverage 19/20 each, joint 18/20.
    s=set(range(20));first=s-{0};second=s-{1}
    assert (F(len(first),20),F(len(second),20),F(len(first&second),20))==(F(19,20),F(19,20),F(9,10))
    return dict(conditional_independence=conditional_independence_fixture(),refusal_as_category=refusal_fixture(),
        raw_bom_distinguishable=True,bom_codepoint_offset=[1,5],normalization_shifts_offsets=[3,2],
        exact_simultaneous_coverage='9/10',separate_packet_slot_counts=True,scientific_acceptance=False)
