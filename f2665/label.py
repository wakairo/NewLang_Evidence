"""印の確かめ。条件を定数4通りにした版を、今のコンパイラに流す。良＝4通り全部が通るはず。悪＝少なくとも1通りで、目的の理由で断られるはず。
python3 label.py newlangc"""
import sys,collections,subprocess,tempfile
from concurrent.futures import ThreadPoolExecutor
import chosen
k=sys.argv[1]
def chk(t):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as f:
        f.write(t); f.flush(); q=subprocess.run([k,'--check',f.name],capture_output=True,text=True); e=q.stderr; return q.returncode,(e[e.find('[')+1:e.find(']')] if q.returncode else ''),e.split(chr(10))[0].split(': ',1)[-1][:170]
def one(g):
    n,kd,ok,t,b=g; return n,ok,[chk(chosen.wrap(n.split('/')[0],b,(x,y))) for x in('true','false') for y in('true','false')]
with ThreadPoolExecutor(4) as p: R=list(p.map(one,chosen.gen()))
c=collections.Counter()
for n,ok,r in R:
    a=[x[0]==0 for x in r]; d=sorted({x[1] for x in r if x[1]})
    if ok=='良': s='良 全部通る' if all(a) else '良 通らない'
    else: s='悪 断る所がある' if not all(a) else '悪 全部通る'
    c[s]+=1
    if s in('良 通らない','悪 全部通る') or '-v' in sys.argv: print(s,n,''.join('1' if x else '0' for x in a),d,'' if ok=='悪' and '-v' in sys.argv else next((x[2] for x in r if x[0]),''))
print(len(R),dict(c))
