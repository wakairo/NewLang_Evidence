"""python3 compare_sets.py SHARD（0〜3）: Track Tの archive で動かし、集合の全部のプログラムで、2つのコンパイラの受理と拒否を比べる。"""
import json,sys,subprocess,tempfile,glob,collections
from concurrent.futures import ThreadPoolExecutor
def strs(o):
    if isinstance(o,str):
        if 'fn main' in o: yield o
    elif isinstance(o,dict):
        for v in o.values(): yield from strs(v)
    elif isinstance(o,list):
        for v in o: yield from strs(v)
T=[]
for f in glob.glob('cycle1[12]-*/*public*.jsonl'):
    if 'entry' in f: continue
    for l in open(f): T+=[(f,s) for s in strs(json.loads(l))]
def r(x):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as t:
        t.write(x[1]); t.flush()
        return x[0],*[subprocess.run([f'/home/user/w/{K}/newlangc','--check',t.name],capture_output=True).returncode for K in('b0','b')]
A=int(sys.argv[1]); T=T[A::4]
with ThreadPoolExecutor(1) as p: print(len(T),collections.Counter((a==0,b==0) for _,a,b in p.map(r,T)))
