# join_room の確保を1回だけ失敗させる。受理してはいけない
import subprocess,os,sys,collections,re
from concurrent.futures import ThreadPoolExecutor
k='/tmp/r5f/b/newlangc'; fs=sys.argv[1:]
def run(f,n): return subprocess.run([k,'--check',f],capture_output=True,text=True,env=dict(os.environ,FAILROOM=str(n)))
def cnt(f): q=run(f,0); return f,q.stderr.count('ROOM '),q.returncode
J=[];C=collections.Counter()
with ThreadPoolExecutor(4) as ex:
    for f,n,rc in ex.map(cnt,fs):
        if rc or not n: C['対象外']+=1; continue
        C['対象']+=1; st=max(1,n//40); J+=[(f,i) for i in list(range(1,n+1,st))]
    def one(j):
        q=run(*j); e=q.stderr; 
        return j,'!!! 受理' if q.returncode==0 else '!!! ASan' if 'Sanitizer' in e else 'メモリ不足' if 'OUT-OF-MEMORY' in e else 'ほか '+e[e.find('[')+1:e.find(']')]
    for j,r in ex.map(one,J):
        C[r]+=1
        if r.startswith(('!!!','ほか')) and C[r]<4: print(r,j)
print(dict(C))
