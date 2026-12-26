# 覚えた答えを毎回やり直して比べる版（@@same／@@DIFF を出す）で、食い違いを数える。判定も main と比べる。
#   python3 shadow.py main 影の版[,影の版…] 組 [開始 終了]
import sys,subprocess,tempfile,re,collections
from concurrent.futures import ThreadPoolExecutor
import same
M=sys.argv[1]; K=sys.argv[2].split(','); s=sys.argv[3]; a,b=(int(x) for x in (sys.argv[4:6] or (0,0)))
def one(q):
    i,t=q
    with tempfile.TemporaryDirectory() as d:
        open(d+'/i.nl','w').write(t); r=[]
        for k in [M,*K]:
            p=subprocess.run([k,'--check','i.nl'],cwd=d,capture_output=True,text=True,timeout=300); e=p.stderr
            if not p.returncode and 'extern(c' not in t:   # Cを出す前の再確認も
                q=subprocess.run([k,*(['--emit-c-library','u'] if 'export(c)' in t else ['--emit-c17-to','o.c']),'i.nl'],cwd=d,capture_output=True,text=True,timeout=300); e+=q.stderr
                import os; [os.remove(d+'/'+f) for f in os.listdir(d) if f!='i.nl']
            r.append((p.returncode,re.sub('@@\\w+\n','',e),collections.Counter(re.findall('@@\\w+',e))))
    return i,r
c=[collections.Counter() for _ in K]; n=0
with ThreadPoolExecutor(4) as e:
    for i,(m,*r) in e.map(one,same.items(s,a,b)):
        n+=1
        for k,x in enumerate(r):
            c[k].update(x[2]); c[k]['当たった例']+=x[2]['@@same']>0
            if x[:2]!=m[:2]: c[k]['判定の違い']+=1; print('!!!',K[k],i,m[:2],x[:2])
            if any('DIFF' in z for z in x[2]): print('!!! DIFF',K[k],i,dict(x[2]))
for k,x in zip(K,c): print(s,a,b,n,k,dict(x))
