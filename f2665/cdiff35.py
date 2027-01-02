"""2つのコンパイラが受理した本の、作ったCを動かして比べる（go(c) の値、確保の失敗0〜11回目、ASan・UBSan、要素の範囲）。usage: cdiff35.py 基準 候補 モジュール 種 本数"""
import sys,subprocess,os,tempfile,re,collections,importlib
A,B,MO,S,N=sys.argv[1:4]+[int(x) for x in sys.argv[4:6]]; sys.argv=['x',A,B]; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import line35; M=importlib.import_module(MO)
from concurrent.futures import ThreadPoolExecutor
D='#include <stdio.h>\n#include "l.h"\nint main(void){ printf("%u %u\\n",(unsigned)go(1),(unsigned)go(0)); return 0; }\n'
def lib(k,p,d):
    os.mkdir(d); open(d+'/p.nl','w').write(p); q=subprocess.run([k,'--emit-c-library',d+'/l',d+'/p.nl'],capture_output=True,text=True)
    return q.returncode,(re.sub(r'.*sha256.*','',open(d+'/l.c').read()) if not q.returncode else q.stderr[:120])
def go(c,d):
    n=c
    n=re.sub(r'(\*const nl_span_\d+ = )(\w+)\.data \+ (\w+);',r'\1\2.data + nl_ck(\3, \2.length);',n)
    open(d+'/l.c','w').write(line35.CK+n); open(d+'/m.c','w').write(D)
    g=subprocess.run(['gcc-14','-w','-O0','-fsanitize=address,undefined','-fno-sanitize-recover','l.c','m.c','-o','x'],cwd=d,capture_output=True,text=True)
    if g.returncode: return 'C組めない '+g.stderr[:200]
    return tuple((q.returncode,q.stdout) for l in (range(-1,8) if 'malloc(' in c else (-1,)) for q in[subprocess.run(['./x'],cwd=d,capture_output=True,text=True,env={**os.environ,'LEFT':str(l)})])
def one(i):
    p=M.prog(S+i)
    with tempfile.TemporaryDirectory() as d:
        a,b=lib(A,p,d+'/a'),lib(B,p,d+'/b')
        if a[0] or b[0]: return S+i,'どちらかが断る' if bool(a[0])==bool(b[0]) else f'!! 合否 {a[0]}→{b[0]} {a[1] if a[0] else b[1]}'
        if a[1]==b[1]: return S+i,'Cが同じ'
        x,y=go(a[1],d+'/a'),go(b[1],d+'/b')
        if x!=y: return S+i,f'!! 動きが違う {x!r:.100} {y!r:.100}'
        return S+i,'動きが同じ' if all(r[0]==0 for r in y) else '動きは同じ、両方止まる '+str(y[0][0])
if __name__=='__main__':
    c=collections.Counter()
    with ThreadPoolExecutor(4) as e:
        for i,o in e.map(one,range(N)):
            c[o[:40]]+=1
            if o[0]=='!': print(i,o)
    print(MO,dict(c))
