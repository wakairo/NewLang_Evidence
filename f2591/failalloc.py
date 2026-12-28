"""確保を1回だけ失敗させる。受理、異常終了、普通の診断になったら知らせる。
python3 failalloc.py newlangc f.so 1本の回数 プログラム…   f.so は failalloc.c を gcc -shared -fPIC で組んだ物"""
import subprocess,sys,os,random,collections,re
from concurrent.futures import ThreadPoolExecutor
k,so,per=sys.argv[1],sys.argv[2],int(sys.argv[3]); r=random.Random(1); J=[]; c=collections.Counter()
def run(f,mode,**e): return subprocess.run([k,mode,f],capture_output=True,text=True,env=dict(os.environ,LD_PRELOAD=so,**e))
for f in sys.argv[4:]:
    for m in('--check','--audit-summaries'):
        q=run(f,m,FAILCOUNT='1'); n=int(re.search(r'ALLOC (\d+)',q.stderr).group(1)); J+=[(f,m,i,q.returncode) for i in r.sample(range(1,n+1),min(per,n))]
def one(j): q=run(j[0],j[1],FAILAT=str(j[2])); return j,q.returncode,q.stderr[:150]
with ThreadPoolExecutor(4) as x:
    for j,rc,e in x.map(one,J):
        t='受理' if rc==0 else '異常終了' if rc<0 else 'メモリ不足' if 'memory' in e.lower() else 'ほか'
        c[t+('(元は受理)' if j[3]==0 else '(元は断る)')]+=1
        if t in('異常終了','ほか') or (rc==0 and j[3]): 
            if c[t+'例']<4: c[t+'例']+=1; print(t,j,e)
print(dict(c))
