# 使えない要約も本体と比べるようにした版（#2596、第34回）：持ち主の表と乱数で、監査の合否が --check と同じか。usage: un34.py 基準 候補 種 本数
import sys,subprocess,tempfile,os,collections
from concurrent.futures import ThreadPoolExecutor
import wide69,sel69,giveback69,neg34
A,B,s,N=sys.argv[1],sys.argv[2],int(sys.argv[3])*10**7,int(sys.argv[4]); T=[x[2] for m in (sel69,giveback69,neg34) for x in m.L]; P=[]
while len(P)<N:
    s+=1
    for cut in (False,True):
        x=wide69.prog(s,cut)
        if x and len(x[0])<16000: P.append(x[0])
T=[t for t in T if isinstance(t,str)]+P
def one(t):
    with tempfile.NamedTemporaryFile('w',suffix='.nl',delete=False) as f: f.write(t)
    r=[subprocess.run([k,o,f.name],capture_output=True,text=True) for k,o in ((A,'--check'),(A,'--audit-summaries'),(B,'--check'),(B,'--audit-summaries'))]; os.unlink(f.name)
    d=sum(l.count('"confirmed":') and '"call"' in l and '"confirmed":0' not in l for l in r[3].stdout.splitlines())
    return tuple(x.returncode for x in r),r[0].stderr==r[2].stderr,d,'WRONG' in r[3].stderr+r[3].stdout
c=collections.Counter(); d=0
with ThreadPoolExecutor(6) as p:
    for rc,same,k,w in p.map(one,T): c[rc,'診断同じ' if same else '!!! 診断が違う','!!! WRONG' if w else '']+=1; d+=k
print(len(T),dict(c),'比べて合った呼出し',d)
