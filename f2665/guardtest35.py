"""守りを1つずつ外し、コンパイラに入っている試験（tests/p2657）のどれが落ちるかを見る。落ちた試験は、最初の行を出す。
usage: guardtest35.py ソースの木 組み立て guards.pyの場所 試験のフォルダ [番号…]"""
import sys,subprocess,os
from concurrent.futures import ThreadPoolExecutor
A=sys.argv[1:]; W,B,GP,TD=A[:4]; sys.argv=['x',W,B,'/nonexistent']; import guards35 as g
K=B+'/newlangc'; J=[('guards',[GP,K]),('rights',[TD+'/rights.py',K]),('shared',[TD+'/shared.py',K,'gcc-14','none'])]+[(n+str(p),[TD+f'/{n}.py',K,'gcc-14','none',str(p),'4']) for n in('selected','edges','loops') for p in range(4)]
def one(j):
    q=subprocess.run([sys.executable,'-B']+j[1],capture_output=True,text=True); L=(q.stdout+q.stderr).strip().split('\n'); return j[0],q.returncode,(L[0] if L[0][:9]!='Traceback' else L[-1])[:170]
def go():
    with ThreadPoolExecutor(4) as e: return list(e.map(one,J))
s=open(g.F).read(); subprocess.run(['ninja','-C',B,'newlangc'],capture_output=True); r=go(); print('元',[x for x in r if x[1]] or '全部緑',flush=True)
for n,d,a,b in g.M:
    if A[4:] and n not in A[4:]: continue
    if s.count(a)!=1: print(n,d,'場所が',s.count(a)); continue
    try:
        open(g.F,'w').write(s.replace(a,b)); q=subprocess.run(['ninja','-C',B,'newlangc'],capture_output=True,text=True)
        if q.returncode: print(n,d,'組めない',flush=True); continue
        f=[x for x in go() if x[1]]; print(n,d,'｜落ちた',[x[0] for x in f] or 'なし'); [print('     ',x[0],x[2]) for x in f if x[0] in('guards','rights','shared')]; sys.stdout.flush()
    finally: open(g.F,'w').write(s)
subprocess.run(['ninja','-C',B,'newlangc'],capture_output=True)
