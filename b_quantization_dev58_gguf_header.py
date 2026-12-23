"""Bounded read-only GGUF v3 header comparison; no tensor data loaded/executed."""
from pathlib import Path
from collections import Counter
import hashlib,struct,json
MAX_HEADER=64*1024*1024
FMT={0:'B',1:'b',2:'H',3:'h',4:'I',5:'i',6:'f',7:'B',10:'Q',11:'q',12:'d'}
def h(b):return hashlib.sha256(b).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':'),allow_nan=False).encode()
def require(ok,msg):
    if not ok:raise ValueError(msg)
class Reader:
    def __init__(self,f):self.f=f
    def read(self,n):
        require(type(n) is int and n>=0 and self.f.tell()+n<=MAX_HEADER,'bounded header')
        b=self.f.read(n);require(len(b)==n,'truncated header');return b
    def n(self,t):return struct.unpack('<'+t,self.read(struct.calcsize('<'+t)))[0]
    def string(self):return self.read(self.n('Q'))
    def value(self,t):
        if t in FMT:return self.read(struct.calcsize('<'+FMT[t]))
        if t==8:return self.string()
        if t==9:
            child=self.n('I');count=self.n('Q');require(count<=2_000_000 and child!=9,'bounded flat array')
            if child in FMT:return self.read(count*struct.calcsize('<'+FMT[child]))
            require(child==8,'unsupported array type')
            for i in range(count):self.string()
            return None
        raise ValueError('unsupported value type')
def header(path):
    with Path(path).open('rb') as f:
        r=Reader(f);require(r.read(4)==b'GGUF' and r.n('I')==3,'GGUF v3 little-endian only');nt=r.n('Q');nk=r.n('Q');require(0<nt<=100000 and 0<nk<=10000,'bounded counts');kv={}
        for i in range(nk):
            name=r.string().decode('utf-8');require(name not in kv,'duplicate metadata key');start=f.tell();t=r.n('I');v=r.value(t);end=f.tell()
            f.seek(start);b=r.read(end-start);kv[name]=dict(type=t,hash=h(b))
        tensors={};types=Counter()
        for i in range(nt):
            n=r.string().decode('utf-8');require(n not in tensors,'duplicate tensor');nd=r.n('I');require(1<=nd<=8,'bounded rank');dims=[r.n('Q') for _ in range(nd)];require(all(d>0 for d in dims),'zero dim');t=r.n('I');off=r.n('Q');tensors[n]=dims;types[str(t)]+=1
        return dict(version=3,metadata=kv,tensor_shapes=tensors,tensor_types=dict(types),header_bytes=f.tell())
def compare(q4,q8):
    a,b=header(q4),header(q8);ka,kb=a['metadata'],b['metadata'];shared={k for k in ka if k.startswith(('tokenizer.','qwen3.')) or k=='general.architecture'}
    second={k for k in kb if k.startswith(('tokenizer.','qwen3.')) or k=='general.architecture'}
    require(shared==second and 'general.architecture' in shared and any(x.startswith('tokenizer.') for x in shared),'required metadata roster')
    require(all(ka[k]==kb[k] for k in shared),'tokenizer/architecture hyperparameter difference')
    require(a['tensor_shapes']==b['tensor_shapes'],'tensor shape difference')
    require(a['tensor_types']!=b['tensor_types'],'expected quantization difference')
    changed=sorted(k for k in set(ka)|set(kb) if ka.get(k)!=kb.get(k))
    return dict(schema='v36_b58_gguf_header_compare_v1',matched_metadata_keys=sorted(shared),matched_metadata_sha256=h(canon({k:ka[k] for k in sorted(shared)})),tensor_shapes_sha256=h(canon(a['tensor_shapes'])),tensor_count=len(a['tensor_shapes']),q4_tensor_types=a['tensor_types'],q8_tensor_types=b['tensor_types'],different_other_metadata_keys=changed,q4_header_bytes=a['header_bytes'],q8_header_bytes=b['header_bytes'],note='metadata/shape equality is necessary, not proof raw source weights identical; pinned published conversion revision and file hashes separate')
if __name__=='__main__':
    import sys
    d=compare(sys.argv[1],sys.argv[2]);print(json.dumps(d,sort_keys=True))
