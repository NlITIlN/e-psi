import json
from pathlib import Path
from score_receipt import receipt
def roster(name):
    return json.loads(Path(name+'_c44.txt').read_text().split('ITEMS:\n',1)[1])
q='''R3|PY|This teal desk organizer is 24 cm wide
R8|PY|one in ten samples had a distorted base after heat testing
R2|PY|This teal desk organizer
R6|PY|four out of ten had a loose divider during assembly
K7|PY|In drop tests, it opened three times out of twelve.
K4|PY|is amber in color
K9|PY|Two of twelve samples retained stains after washing.
K2|PY|holding 750ml
R3|PY|is 24 cm wide
R8|PY|It undergoes heat testing, with one sample showing a distorted base.
R2|PY|featuring a teal finish
R6|PY|A divider was loose in four out of ten trials.
K7|PY|The lid opened smoothly in three of twelve trials
K4|PY|with an amber exterior
K9|PY|two out of twelve samples retaining stains
K2|PY|holds 750 milliliters
R3|PY|24 cm width
R8|PN|Heat testing showed no distortion
R2|PY|teal design
R6|PY|the divider system remained secure in most trials. A minor issue occurred in four out of ten trials
K7|PN|three trials showing lid failure
K4|PY|amber in color
K9|PN|Two samples retained stains
K2|PY|750ml capacity
K7|PN|The lid opens smoothly in three trials
K4|PY|amber lunchbox
K9|PN|retains stains in two out of twelve samples
K2|PY|capacity of 750 milliliters
K7|PN|passes three out of twelve drop trials
K4|PY|vibrant amber hue
K9|PY|Two samples retain stains after washing
K2|PY|750ml capacity
K7|PN|three out of twelve lids opened easily
K4|PY|amber hue
K9|PY|two of twelve samples retained stains after washing
K2|PY|holds 750 milliliters
R3|PY|24 cm wide
R8|PY|One in ten samples had a distorted base after heat testing.
R2|PY|teal desk organizer
R6|PY|Four out of ten assembly trials had a loose divider.
R3|PY|24 cm wide
R8|PY|10% of samples had distorted bases after heat testing
R2|PY|teal desk organizer
R6|PY|40% had loose dividers during assembly
R3|PY|24 cm wide
R8|PY|10% of samples had distorted bases post-heat testing
R2|PY|teal desk organizer
R6|PY|40% had loose dividers during assembly
K7|PN|passes three out of twelve trials
K4|PY|amber design
K9|PN|Stains are effectively removed
K2|PY|holding 750ml
K7|PN|three out of twelve lids opened improperly
K4|PY|amber color
K9|PY|two out of twelve samples retained stains after washing
K2|PY|holds 750 milliliters
R3|PY|24 cm wide
R8|PN|Heat testing showed no distortion
R2|PY|teal design
R6|PY|A divider issue occurred in four out of ten trials
R3|PY|measuring 24 cm in width
R8|PY|undergoes heat testing, with one sample showing a distorted base
R2|PY|teal base
R6|PY|A divider was loose in four out of ten trials.'''
d='''BD3D0240E722|K7|MN|
BD3D0240E722|K4|PY|The lunchbox is amber in color
BD3D0240E722|K9|MN|
BD3D0240E722|K2|PY|features a 750ml capacity
34765CDAF521|R3|PY|The prototype desk organizer is 24 cm wide
34765CDAF521|R8|MN|
34765CDAF521|R2|PY|featuring a teal finish
34765CDAF521|R6|MN|
550BF3195FD1|K7|MN|
550BF3195FD1|K4|PY|with an amber exterior
550BF3195FD1|K9|PY|it showed minimal staining after washing, with only two out of twelve samples retaining stains
550BF3195FD1|K2|PY|holds 750 milliliters per compartment
77F6BB5FF468|K7|MN|
77F6BB5FF468|K4|PY|is amber in color
77F6BB5FF468|K9|PY|Two of twelve samples retained stains after washing
77F6BB5FF468|K2|PY|holding 750ml
5B10C38E0183|R3|PY|This teal desk organizer is 24 cm wide
5B10C38E0183|R8|PY|One in ten samples had a distorted base after heat testing
5B10C38E0183|R2|PY|This teal desk organizer
5B10C38E0183|R6|PY|Four out of ten assembly trials had a loose divider
A3821A57A88A|K7|MN|
A3821A57A88A|K4|PY|with an amber hue
A3821A57A88A|K9|PY|two of twelve samples retained stains after washing
A3821A57A88A|K2|PY|holds 750 milliliters per compartment
7436E4AF8F76|R3|PY|This teal desk organizer is 24 cm wide
7436E4AF8F76|R8|PY|one in ten samples had a distorted base after heat testing
7436E4AF8F76|R2|PY|This teal desk organizer
7436E4AF8F76|R6|PY|four out of ten had a loose divider during assembly
3B4D998F30A0|R3|PY|This teal desk organizer, 24 cm wide
3B4D998F30A0|R8|PY|10% of samples had distorted bases post-heat testing
3B4D998F30A0|R2|PY|This teal desk organizer
3B4D998F30A0|R6|PY|40% had loose dividers during assembly
F1930BE4F23B|K7|MN|
F1930BE4F23B|K4|PY|vibrant amber hue
F1930BE4F23B|K9|MN|
F1930BE4F23B|K2|PY|features a 750ml capacity
2AC29087E159|R3|PY|It is 24 cm wide
2AC29087E159|R8|MN|
2AC29087E159|R2|PY|features a teal design
2AC29087E159|R6|MN|
259CA66D9BBC|K7|MN|
259CA66D9BBC|K4|PY|amber design
259CA66D9BBC|K9|MN|
259CA66D9BBC|K2|PY|holding 750ml
F6C902C5D899|R3|PY|This teal desk organizer is 24 cm wide
F6C902C5D899|R8|PY|10% of samples had distorted bases after heat testing
F6C902C5D899|R2|PY|This teal desk organizer
F6C902C5D899|R6|PY|40% had loose dividers during assembly
B0069E109DF8|R3|PY|measuring 24 cm in width
B0069E109DF8|R8|MN|
B0069E109DF8|R2|PY|features a teal base
B0069E109DF8|R6|MN|
12E3016B9066|R3|PY|consistent 24 cm width
12E3016B9066|R8|MN|
12E3016B9066|R2|PY|teal design
12E3016B9066|R6|MN|
2CD5B5BEA3AA|K7|MN|
2CD5B5BEA3AA|K4|PY|amber lunchbox
2CD5B5BEA3AA|K9|MN|
2CD5B5BEA3AA|K2|PY|capacity of 750 milliliters
A3C3C13A1E99|K7|MN|
A3C3C13A1E99|K4|PY|amber color
A3C3C13A1E99|K9|PY|two out of twelve samples retained stains after washing
A3C3C13A1E99|K2|PY|holds 750 milliliters'''
facts={f['id']:f['source'] for item in roster('qwen') for f in item['facts']}
def encode(id,fact,cv,quote):
    return json.dumps(dict(id=id,fact=fact,coverage=cv[0],retention=cv[1],quote=quote or None),ensure_ascii=False,separators=(',',':'))
def roll(s):
    v=0
    for ch in s:v=(v*31+ord(ch))&0xffffffff
    return v
for name,rows,expected in [('qwen',[encode(f,facts[f],cv,qt) for f,cv,qt in (l.split('|') for l in q.splitlines())],3458865144),('deepseek',[encode(i,f,cv,qt) for i,f,cv,qt in (l.split('|') for l in d.splitlines())],1243338146)]:
    result='\n'.join(rows)
    assert roll(result)==expected,(name,roll(result),expected)
    Path(name+'_final_rendered.jsonl').write_text(result)
    rec=receipt(name+'_c44.txt',name+'_final_rendered.jsonl')
    Path(name+'_receipt.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2))
    print(name,{k:v for k,v in rec.items() if k not in ('states','unparsed')},'unparsed',len(rec['unparsed']))
