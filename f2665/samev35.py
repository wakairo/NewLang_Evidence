"""stage35 の集合で、基準と候補の合否と診断の番号を比べる。usage: samev35.py 基準 候補 集合…"""
import sys,subprocess,re,collections
A,B,*S=sys.argv[1:]; sys.argv=['x',B]; import stage35
from concurrent.futures import ThreadPoolExecutor
def ck(k,p): q=subprocess.run([k,'--check','/dev/stdin'],input=p,capture_output=True,text=True); return q.returncode,q.stderr
for s in S:
    L=stage35.load(s); c=collections.Counter(); D=[]
    def one(t): return t[0],ck(A,t[1]),ck(B,t[1])
    with ThreadPoolExecutor(4) as e:
        for n,a,b in e.map(one,L):
            k='同じ' if a==b else '新しく受理' if not b[0] else '失う' if not a[0] else '文だけ'; c[k]+=1
            if k!='同じ': m=re.search(r'\[([A-Z0-9-]+)\]',a[1]); D.append((k,n,m and m[1],b[1][:120] if b[0] else ''))
    print(s,len(L),dict(c),collections.Counter((d[0],d[2]) for d in D).most_common(5),[d[1] for d in D][:5],[d for d in D if d[0]=='失う'][:3],flush=True)
