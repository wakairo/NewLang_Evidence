"""関数の定義が、要約だけで決まったか、本体を開いたか、その前の断りの理由は何か。
使い方: why.py NEWLANGC(why.patch を当てた物) 木の根 入力の一覧"""
import subprocess,sys,collections as C
from concurrent.futures import ThreadPoolExecutor
N,R,L=sys.argv[1:4]
def one(f):
    try: r=subprocess.run([N,'--trace-definition-proofs',f],cwd=R,capture_output=True,text=True,errors='replace',timeout=6)
    except subprocess.TimeoutExpired: return f,None,[]
    return f,r.returncode,[l.split('\t') for l in (r.stdout+r.stderr).split('\n') if l.count('\t')>=7]
n=C.Counter(); why=C.Counter(); ex=C.defaultdict(list); files=C.defaultdict(set)
with ThreadPoolExecutor(4) as p:
    for f,rc,rows in p.map(one,open(L).read().split()):
        n['入力 '+('時間' if rc is None else '受理' if rc==0 else '断る')]+=1
        if rc!=0: continue
        by=C.defaultdict(list)
        for r in rows: by[r[0]].append(r)
        for g,t in by.items():
            first=t[0]
            if first[1]=='bodies': n['はじめから本体（呼出しなし、循環、特別な形）']+=1; continue
            if any(x[1]=='summaries' and x[3]=='pass' for x in t):
                n['要約で決まる'+('（広い探し方）' if first[3]!='pass' else '')]+=1; continue
            n['本体を開いた']+=1; k=(first[6],first[7][:110]); why[k]+=1; files[k].add(f); ex[k].append(f+':'+g)
for k,v in n.items(): print(v,k)
print()
for k,v in why.most_common(): print(v,len(files[k]),*k,ex[k][:2],sep='\t')
