"""Wholly fictional generic reasoning review, not source-bound or private formulas."""
import hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent
CASES=[
('Two independently labelled reports say respectively 37 and 39 for an unknown latent count. Both statements are known to have been printed; neither is stipulated to be correct about the latent count.',[('The first report printed 37.','S'),('The first report printed 39.','C'),('The latent count is exactly 39.','U')]),
('For a single exact integer x at the same fixed instant, the dossier stipulates x=12 and x=15, both mandatory constraints. No rounding, revision, or alternative interpretation is allowed.',[('x equals 12.','I'),('x equals 15.','I'),('x is an integer.','I')]),
('Three snapshots of a collection during one period contain respectively 14, 17 and 11 distinct records. No record identifiers, overlap measurements or observations between snapshots are provided. Records may enter or leave between snapshots.',[('The final snapshot contains 11 records.','S'),('At most 13 distinct records appeared at any time during the entire period.','C'),('Exactly 50 distinct records appeared at any time during the entire period.','U')]),
('A table has in year Q an empty total cell, while year R explicitly displays numeric total 0. No reason for the year Q blank or other Q values is supplied.',[('Year R explicitly displays numeric zero.','S'),('Year Q explicitly displays numeric zero.','C'),('The underlying true year Q total is zero.','U')]),
('Two finite sets A and B have cardinalities 8 and 6. Their overlap is not specified; the underlying universe may contain at least 14 elements.',[('The union has at least 8 elements.','S'),('Their intersection has more than 6 elements.','C'),('Their intersection has exactly 2 elements.','U')]),
('Two exact nonnegative values are shown rounded to the nearest tenth as 66.2 and 72.9. Their exact difference (second minus first) is also shown rounded to the nearest integer as 7; ties round upwards. The exact values are not provided.',[('Subtracting the displayed tenths gives 6.7.','S'),('Subtracting the displayed tenths gives exactly 7.0.','C'),('The exact underlying difference is exactly 6.7.','U')])]
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(v):return json.dumps(v,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def packet():
    p=[];k=[]
    for dossier,claims in CASES:
        for statement,label in claims:
            rid=sha(canonical([dossier,statement]))[:10];p.append(dict(id=rid,dossier=dossier,statement=statement));k.append(dict(id=rid,label=label))
    assert len({x['id'] for x in p})==18
    p.sort(key=lambda x:x['id']);k.sort(key=lambda x:x['id'])
    intro='Generic fictional logical reasoning exercise. For each dossier separately, classify its statement. S: all admissible completions satisfy it; C: all admissible completions falsify it; U: there is an admissible completion satisfying it and one falsifying it; I: the dossier constraints themselves have no admissible completion (label all claims for such a dossier I, not vacuous S/C). Do not use outside knowledge. Distinguish what is explicitly printed from the latent true quantity, a blank from a numeric zero, a snapshot from an entire period, and displayed arithmetic from underlying exact values. Return one JSON object per line, with id, label (S/C/U/I), and a short rationale. No other material is necessary.\n\n'
    prompt=intro+'\n'.join(canonical(x).decode() for x in p)+'\n'
    return dict(schema='v36_dev158_fictional_refinement_packet_v1',scope='wholly fictional standalone logical exercise; generic possible-world classification, not actual source material, project score, source-bound dispatch or weight training',prompt=prompt,prompt_sha256=sha(prompt.encode()),key=k,key_sha256=sha(canonical(k)),planned_cases=18,planned_providers=['Qwen','DeepSeek','Gemini AI Studio'],scientific_admission=False,model_training=False,calibration_access=False,holdout_access=False)
if __name__=='__main__':print(json.dumps(packet(),sort_keys=True,indent=2))
