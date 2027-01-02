"""lost.py OLD NEW SET…: verdict changes on F's random sets, and how many definitions go by shown summaries"""
import sys,subprocess,collections,os
from concurrent.futures import ThreadPoolExecutor
A,B=sys.argv[1:3]; S=sys.argv[3:]; sys.argv=['x',B]; sys.path.insert(0,'/tmp/f35n/f2665'); os.chdir('/tmp/f35n/f2665')
import stage35
def ck(b,p): q=subprocess.run([b,'--trace-definition-proofs','/dev/stdin'],input=p,capture_output=True,text=True); return q.returncode,q.stderr.split('\n')[0][:120],q.stdout.count('\tsummaries\t')
def one(t): return t[0],ck(A,t[1]),ck(B,t[1])
T=collections.Counter(); ex={}
for w in S:
    with ThreadPoolExecutor(4) as E:
        for n,a,b in E.map(one,stage35.load(w)):
            k=(w.split(':')[0],a[0],b[0]) if a[0]!=b[0] else (w.split(':')[0],a[0],'diag' if a[1]!=b[1] else 'same'); T[k]+=1; ex.setdefault(k,(n,a[1],b[1])); T[w.split(':')[0],'by summaries']+=b[2]; T[w.split(':')[0],'by summaries before']+=a[2]
for k,v in sorted(T.items(),key=str): print(v,k,ex.get(k) if 'same' not in k else '')
