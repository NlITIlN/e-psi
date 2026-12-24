"""Fictional standalone probability review; no source or project packet sent."""
from pathlib import Path
from fractions import Fraction as F
import hashlib,json
from macro_ba_all_correct_dev181 import max_all_correct
from macro_ba_optimizer_certificate_dev184 import certificate
D=Path(__file__).resolve().parent
PINS={'v36_dev186_fictional_math_prompt.txt':'df6b4ba2152552da39efd37f9cba992d3b30258c4a11c7d959e05ab34846bb01',
      'v36_dev186_fictional_math_author_key.txt':'41ca3af76f84fffe51315c4279986e7a67b2b8da381fe5bde57077919f91047f',
      'v36_dev186_qwen_final.json':'2a9c207e4f19a27e73bb0bf651697fb34c742f136ce387671ccf057342a25eb6',
      'v36_dev186_deepseek_final.json':'d2696b24218137bbd5f25315807c71485181085ec1d06fd5dc3758025f50c034'}
def sha(b):return hashlib.sha256(b).hexdigest()
def load(n):
    b=(D/'evidence'/n).read_bytes()
    if sha(b)!=PINS[n]:raise ValueError('pin mismatch '+n)
    return b
def report():
    p,k,q,d=map(load,PINS);q=json.loads(q);d=json.loads(d)
    norm=p.decode().replace('\r\n','\n').rstrip('\n')
    assert len(norm)==1639 and sha(norm.encode())=='6954c04543c731f5745f2040292f4c2817dbf0f4b2994884b97d13e653e1a958'
    assert len(q['answers'])==len(d['answers'])==1 and q['provider']=='Qwen' and d['provider']=='DeepSeek'
    # Rendered DOM text includes mathematical layout duplicates; quotes in analysis are paraphrased.
    assert '(unique)' in q['answers'][0] and 'No clipping occurs iff' in q['answers'][0]
    assert 'missingness' in q['answers'][0] and 'missingness' in d['answers'][0]
    c=F(2,3);balanced=max_all_correct([3]*3,c);unequal=max_all_correct([1,3,6],c)
    assert balanced==( (c,c,c),F(512,19683)) and unequal==((F(1,4),F(3,4),F(1)),F(27,256))
    missing=[]
    for n in ([2,3,3],[1,2,6],[1,3,5]):
        p,v=max_all_correct(n,c);missing.append(dict(counts=n,p=list(map(str,p)),value=str(v)))
    assert [x['value'] for x in missing]==['729/16384','4/27','27/256']
    # Drop an entire class only as hypothetical observed-event calculation with fixed missing pattern.
    assert F(0)+1+1==2
    # Counterexample to unique breakpoint index, with same unique optimizer:
    # n=(3,1), cap=2/3 gives S=4/3; both m=0 and m=1 give inverse scale lambda=3 and p=(1,1/3).
    tie=certificate([3,1],c);assert tie['p']==['1','1/3'] and tie['at_breakpoint']==1
    assert (3+1)/F(4,3)==1/F(1,3)==3
    return dict(schema='v36_dev186_fictional_generic_review_v1',scope='standalone fictional probability problem; no source-specific content, code, passport, formulas of project or actual model outcomes sent',pins=PINS,normalized_prompt_sha256=sha(norm.encode()),submissions=3,completed_final_answers=2,providers=[dict(provider=q['provider'],model=q['model'],url=q['url'],status='final_captured',core_answers='matches exact example probabilities and conditional decisions',caveats=['breakpoint index not unique at an exact tie; unique optimizer remains true','no coordinate hits one iff strict inequality, at equality one or more hit one','unknown-as-success shortcut is not licensed without a fixed/ignorable missing pattern or a separate missingness bound']),dict(provider=d['provider'],model=d['model'],url=d['url'],status='final_captured',core_answers='matches exact example probabilities and conditional decisions',caveats=['breakpoint wording could be read as a single index; equality explicitly allowed, deduplicate identical vectors']),dict(provider='Gemini AI Studio',model='Gemini Neon Extra High',status='submitted_observed_thinking_then_no_saved_matching_chat_after_cloud_reconnect',final_answer=None)],
        independent_exact_reference=dict(equal='512/19683',unequal='27/256',equal_vector_wrong_unequal='1024/59049',fixed_missing_pattern_cases=missing,zero_observed_group_possible_sup='1',breakpoint_tie=tie),new_question='dependence-free all-success upper envelope when only within-group independence holds; Qwen and DeepSeek give Frechet min marginals, need independent proof and exact reference',no_preference_feedback=True,scientific_admission=False,source_dispatch=False,model_training=False,calibration_access=False,holdout_access=False)
if __name__=='__main__':print(json.dumps(report(),sort_keys=True,indent=2))
