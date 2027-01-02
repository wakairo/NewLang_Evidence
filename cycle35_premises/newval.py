"""新しく通る本: 候補のCと、書き換えた本から基準が作ったCを、c の2通りと確保の失敗12通りで比べる"""
import sys,subprocess,collections,os,tempfile,re
sys.path.insert(0,__import__('os').environ['F2665']); A,B=sys.argv[1:3]; S=sys.argv[3:]; sys.argv=['x',B]
import stage35,deadarm35; sys.argv=['x',A,B]; import line35,runarm35
from concurrent.futures import ThreadPoolExecutor as E
def ck(k,p): return subprocess.run([k,'--check','/dev/stdin'],input=p,capture_output=True,text=True).returncode
def rew(t):
    for r in (deadarm35.rewrite(t),runarm35.unroll(t)):
        if r!=t and not ck(A,r): return r
    return runarm35.main_way(A,runarm35.unroll(t))
D='#include <stdio.h>\n#include "l.h"\nint main(void){ printf("%u %u\\n",(unsigned)go(1),(unsigned)go(0)); return 0; }\n'
def out(k,p):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/p.nl','w').write(p); q=subprocess.run([k,'--emit-c-library',d+'/l',d+'/p.nl'],capture_output=True,text=True)
        if q.returncode: return 'C無し '+q.stderr[:150]
        c=open(d+'/l.c').read(); i=[m.end() for m in re.finditer(r'^#include.*\n',c,re.M)][-1]; open(d+'/l.c','w').write(c[:i]+line35.CK+c[i:]); open(d+'/m.c','w').write(D)
        g=subprocess.run(['gcc-14','-w','-g','-fsanitize=address,undefined','-fno-sanitize-recover','l.c','m.c','-o','x'],cwd=d,capture_output=True,text=True)
        if g.returncode: return 'C組めない '+g.stderr[:200]
        R=[]
        for l in range(-1,12):
            q=subprocess.run(['./x'],cwd=d,capture_output=True,text=True,env={**os.environ,'LEFT':str(l)}); R.append((q.returncode,q.stdout,q.stderr[:80]))
        return tuple(R)
def one(t):
    if not ck(A,t[1]) or ck(B,t[1]): return
    r=rew(t[1]); r=re.sub(r'(?m)^fn main\(\) -> unit \{.*$','fn main() -> unit { unit }',r)
    return t[0],out(B,t[1]),out(A,r)
n=collections.Counter()
for s in S:
  with E(4) as ex:
    for x in ex.map(one,stage35.load(s)):
        if x:
            ok=x[1]==x[2] and isinstance(x[1],tuple) and all(r[0]==0 for r in x[1]); n['同じ、報告0' if ok else '違う']+=1
            if not ok: print(x[0],str(x[1])[:300],str(x[2])[:300])
print(n)
