"""監査の definition の行から、定義が何で決まったかと、本体を開いた理由を数える。
使い方: defs33.py NEWLANGC 木の根 入力の一覧"""
import subprocess,sys,json,collections as C
from concurrent.futures import ThreadPoolExecutor
N,R,L=sys.argv[1:4]
def one(f):
    try: r=subprocess.run([N,'--audit-summaries',f],cwd=R,capture_output=True,text=True,errors='replace',timeout=30)
    except subprocess.TimeoutExpired: return f,None,[]
    return f,subprocess.run([N,'--check',f],cwd=R,capture_output=True).returncode,[json.loads(l) for l in r.stdout.splitlines()]
n=C.Counter(); d=C.Counter(); why=C.defaultdict(list); part=C.Counter(); none=[]
with ThreadPoolExecutor(4) as p:
    for f,rc,rows in p.map(one,open(L).read().split()):
        n['入力 '+('時間' if rc is None else '受理' if rc==0 else '断る')]+=1
        if rc!=0: continue
        for r in rows:
            if 'definition' not in r: continue
            d[r['decided']]+=1
            if r['decided']=='bodies':
                if not r['opened']: none.append(f+':'+r['definition'])
                why[r['opened']].append(f+':'+r['definition']+'@'+r.get('asked','-'))
            elif r['opened']: part[r['opened']]+=1
for k,v in [*n.items(),*d.items()]: print(v,k,sep='\t')
print(len(none),'理由の無い定義',*none[:5],sep='\t'); print()
for k,v in sorted(why.items(),key=lambda x:-len(x[1])): print(len(v),len({x.split(':')[0] for x in v}),k,*v[:2],sep='\t')
print('\n要約で決まったが、一部の呼出しだけ本体を見た定義')
for k,v in part.most_common(): print(v,k,sep='\t')
