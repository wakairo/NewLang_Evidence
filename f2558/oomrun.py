# 記憶の確保を1つ（または、そこから全部）失敗させ、断るはずの物が受理に変わらないか、異常終了しないかを見る。
#   gcc -shared -fPIC -O1 oom.c -o oom.so;  python3 oomrun.py oom.so newlangc 例の置き場 [1つの例で試す点の数]
import sys,os,re,subprocess,collections,random
from concurrent.futures import ThreadPoolExecutor
so,K,P=sys.argv[1:4]; N=int(sys.argv[4]) if len(sys.argv)>4 else 120
def go(f,**e): return subprocess.run([K,'--check',P+'/'+f],capture_output=True,text=True,env={**os.environ,'LD_PRELOAD':so,**e})
fs=sorted((f for f in os.listdir(P) if f.endswith('.nl')),key=lambda f:os.path.getsize(P+'/'+f)); by={}
ex=ThreadPoolExecutor(4)
for f,q in zip(fs,ex.map(lambda f:subprocess.run([K,'--check',P+'/'+f],capture_output=True,text=True),fs)):
    m=re.search(r'\[([\w-]+)\]',q.stderr); q.returncode>0 and m and by.setdefault(m[1],[]).append(f)
r=random.Random(1); pick=[(k,f) for k,v in by.items() for f in dict.fromkeys([v[0],r.choice(v),v[len(v)//2]])]
print('診断の種類',len(by),'例',len(pick)); c=collections.Counter()
def one(a):
    k,f=a; q=go(f,COUNT='1'); n=int(re.search(r'@@(\d+)',q.stderr)[1]); o=[]
    for i in sorted(set(random.Random(f).sample(range(1,n+1),min(n,N)))):
        for e in({'FAIL_AT':str(i)},{'FAIL_AT':str(i),'FAIL_ON':'1'}): z=go(f,**e); m=re.search(r'\[([\w-]+)\]',z.stderr); o.append((z.returncode,m and m[1],i,len(e)))
    return k,f,o
for k,f,o in ex.map(one,pick):
    for rc,m,i,e in o:
        c['受理に変わった' if rc==0 else '異常終了' if rc<0 else '確保の失敗として断る' if m and 'MEMORY' in m or m is None else '同じ診断' if m==k else '別の診断 ']+=1
        if rc==0 or rc<0: print('!!!',k,f,'確保',i,'から全部' if e==2 else '1つ','終了',rc)
print(dict(c))
