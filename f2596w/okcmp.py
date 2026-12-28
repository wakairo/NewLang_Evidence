import sys,glob,subprocess,collections,os
from concurrent.futures import ThreadPoolExecutor as T
# okcmp.py 基準 候補 I N: 公開の全件の終了コードと最初の診断
A,B,I,N=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); fs=sorted(glob.glob('/tmp/pool/*.nl'))[I::N]
def r(x,f):
    try: p=subprocess.run([x,'--check',f],capture_output=True,text=True,timeout=100)
    except subprocess.TimeoutExpired: return 'timeout',''
    e=[l for l in p.stderr.split('\n') if 'error' in l]; return p.returncode,e[0] if e else ''
def one(f): return f,r(A,f),r(B,f)
c=collections.Counter()
for f,a,b in T(4).map(one,fs):
    k='同じ' if a==b else '合否違う' if a[0]!=b[0] else '診断違う'; c[k]+=1
    if k!='同じ': print(k,f,a,b)
print(dict(c),len(fs))
