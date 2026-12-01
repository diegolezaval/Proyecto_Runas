"""Recover the byte-identical complete causal result from its pinned baseline and delta."""
import gzip,hashlib,json
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/"caras_causal_31625_20261201"
BSHA="1f2d274f3052b58cf11c45d90621583c3c05f6169542b2d9161d946bbc900a85"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read_parts(path,pattern):
    return gzip.decompress(b"".join(p.read_bytes() for p in sorted(path.glob(pattern))))
def serialize(v):return (json.dumps(v,separators=(",",":"),allow_nan=False)+"\n").encode()
def equal(a,b):
    return a==b and serialize(a)==serialize(b)
def delta(old,new):
    if equal(old,new):return None
    if isinstance(old,dict) and isinstance(new,dict):
        data=[(k,delta(old[k],v) if k in old else ["s",v]) for k,v in new.items()]
        if old.keys()==new.keys() and list(old)==list(new):
            return ["d",[(k,ins) for k,ins in data if ins is not None]]
        return ["o",data]
    if isinstance(old,list) and isinstance(new,list):
        front=0
        while front<min(len(old),len(new)) and equal(old[front],new[front]):front+=1
        if front>0:return ["l",front,new[front:]]
    return ["s",new]
def rebuild(old,ins):
    if ins is None:return old
    tag=ins[0]
    if tag=="s":return ins[1]
    if tag=="l":return old[:ins[1]]+ins[2]
    if tag=="d":
        edits=dict(ins[1])
        return {k:rebuild(v,edits[k]) if k in edits else v for k,v in old.items()}
    if tag=="o":return {k:rebuild(old.get(k),v) for k,v in ins[1]}
    raise ValueError(tag)
def input_base():
    raw=read_parts(BASE,"resultado.json.gz.parte*")
    assert sha(raw)==BSHA
    return json.loads(raw)
def main():
    baseline=input_base()
    manifest=json.loads((HERE/"RECUPERACION.json").read_text())
    raw=read_parts(HERE,"delta.json.gz.parte*")
    assert sha(raw)==manifest["delta_sha256"]
    recovered=serialize(rebuild(baseline,json.loads(raw)))
    assert sha(recovered)==manifest["reproduccion"]["sha256"]
    (HERE/"resultado_recuperado.json").write_bytes(recovered)
    print(sha(recovered))
if __name__=="__main__":main()
