import sys,re,subprocess,collections,itertools,tempfile,os; sys.path.insert(0,'.'); import ownlost36 as M
from concurrent.futures import ThreadPoolExecutor
"""ownlost36.py の印の確かめ: 条件を定数4通りにした版を流し、良い本はCにしてASanで動かす。usage: ownlostlab36.py newlangc 間隔 始め"""
K=sys.argv[1]
N=int(sys.argv[2]); off=int(sys.argv[3])
real=itertools.product
def badc(c,C,E):
    M.itertools=type('I',(),{'product':staticmethod(lambda *a:[(C,E)])}); r=M.bad(c); M.itertools=itertools; return r
J=[]
for i in range(off,len(M.L),N):
    c=M.L[i]; s=M.text(c)
    for C,E in real((1,0),(1,0)):
        t=s.replace('fn go(c: bool, e: bool) -> u8 {','fn go() -> u8 { let c = %s; let e = %s;'%(['false','true'][C],['false','true'][E])); J.append((i,C,E,badc(c,C,E),t))
def one(j):
    q=subprocess.run([K,'--check','/dev/stdin'],input=j[4],capture_output=True,text=True); m=re.search(r'\[(.*?)\]',q.stderr); return j[:4],m[1] if q.returncode else '受理'
D='#include "l.h"\nint main(void){ for(int i=0;i<4;++i) go(i&1,i>>1); return 0; }\n'
def run(i):
    s=M.text(M.L[i])
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(s); p=subprocess.run([K,'--emit-c-library',d+'/l',d+'/a.nl'],capture_output=True,text=True)
        if p.returncode: return '断る' if subprocess.run([K,'--check',d+'/a.nl'],capture_output=True).returncode else f'Cにならない {i}'
        open(d+'/m.c','w').write(D); g=subprocess.run([os.environ.get('CC','gcc-14'),'-w','-O0','-fsanitize=address,undefined','-fno-sanitize-recover','l.c','m.c','-o','x'],cwd=d,capture_output=True)
        if g.returncode: return f'組めない {i}'
        return '動く' if subprocess.run(['./x'],cwd=d,capture_output=True).returncode==0 else f'止まる {i}'
with ThreadPoolExecutor(4) as e:
    R=list(e.map(one,J)); print(collections.Counter(('悪' if j[3] else '良',w) for j,w in R).most_common()); ex={}
    [ex.setdefault(('悪' if j[3] else '良',w),[]).append(j[:3]) for j,w in R]; [print(k,v[:4]) for k,v in ex.items() if (k[0]=='悪')==(k[1]=='受理')]
    print(collections.Counter(e.map(run,[i for i in range(off,len(M.L),N) if not M.bad(M.L[i])])).most_common(8))
