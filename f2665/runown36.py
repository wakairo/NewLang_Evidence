"""持ち主の表の「良」の本を、版ごとに `--emit-c-library` でCにし、ASan（漏れも）・UBSanつきで動かして、答えをくらべる。
usage: runown36.py 表(own36|ownword36|owntwin36|ownhole36) 間隔 コンパイラ…"""
import sys,subprocess,tempfile,collections,importlib,re,os
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
T=importlib.import_module(sys.argv[1]); n=int(sys.argv[2]); KS=sys.argv[3:]
L=[(x[3],x[4]) for x in T.L] if sys.argv[1]=='own36' else None
text=(lambda i:L[i][1]) if L else (lambda i:(getattr(T,'prog',None) or T.text)(T.L[i])); good=(lambda i:L[i][0]) if L else (lambda i:not T.bad(T.L[i]))
def one(i):
    if not good(i): return i,None
    s=text(i); f=re.search(r'export\(c\) fn (\w+)\((.*?)\)',s)
    if not f: return i,('入口なし',)
    A=[[0,1] if 'bool' in p else [0,3,9,200] for p in f[2].split(',') if p.strip()]; import itertools; o=[]
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(s)
        for j,K in enumerate(KS):
            if subprocess.run([K,'--check',d+'/a.nl'],capture_output=True).returncode: o.append('断る'); continue
            if subprocess.run([K,'--emit-c-library',f'{d}/l{j}',d+'/a.nl'],capture_output=True).returncode: o.append('Cにできない'); continue
            open(f'{d}/m{j}.c','w').write(f'#include <stdio.h>\n#include "l{j}.h"\nint main(void){{ '+''.join(f'printf("%d ",(int){f[1]}({",".join(map(str,a))})); ' for a in itertools.product(*A))+'return 0; }\n')
            g=subprocess.run(['gcc-14','-w','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all',f'l{j}.c',f'm{j}.c','-o',f'x{j}'],cwd=d,capture_output=True,text=True)
            if g.returncode: o.append('組めない '+g.stderr[:150]); continue
            r=subprocess.run([f'./x{j}'],cwd=d,capture_output=True,text=True,timeout=20); o.append((r.returncode,r.stdout) if r.returncode==0 else '!!! '+r.stderr[:120])
    v=[x for x in o if isinstance(x,tuple)]
    return i,tuple('動く' if isinstance(x,tuple) else x for x in o)+(('答えが同じ' if len(set(v))<2 else '!!! 答えが違う'),)
C=collections.Counter(); ex={}
with ThreadPoolExecutor(4) as p:
    for i,o in p.map(one,range(0,len(L or T.L),n)):
        if o: C[o]+=1; ex.setdefault(o,i)
for k,v in C.most_common(20): print(v,k,'例',ex[k])
