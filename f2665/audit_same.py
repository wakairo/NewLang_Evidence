# 監査：mainと終了コード・比べた中身が同じか、全定義に行があるか
import subprocess,os,sys,json,collections,random
from concurrent.futures import ThreadPoolExecutor
A,B,N=sys.argv[1],sys.argv[2],int(sys.argv[3]); only=len(sys.argv)>4
fs=[d+'/'+f for d in('/tmp/trk','/tmp/pool') for f in sorted(os.listdir(d))][::N]
def run(k,f):
    try: q=subprocess.run([k,'--audit-summaries',f],capture_output=True,timeout=60)
    except subprocess.TimeoutExpired: return None
    return q.returncode,q.stdout.decode(errors='replace'),q.stderr.decode(errors='replace')
NEW={'place','opened','asked','decided','opened_definitions','opened_calls'}; REN={'reused':'answered','not_compared':'skipped'}
def norm(t):
    o=[]
    for l in t.split('\n'):
        if not l.startswith('{'): o.append(l); continue
        j=json.loads(l)
        if 'definition' in j: continue
        o.append({REN.get(x,x):y for x,y in j.items() if x not in NEW})
    return o
def one(f):
    b=run(B,f)
    if b is None: return '時間',f
    if b[0]<0 or 'Sanitizer' in b[2] or 'runtime error' in b[2]: return '!!! 落ちる',f
    if only: return '無事',f
    a=run(A,f)
    if a is None: return '基準が時間',f
    if a[0]!=b[0]: return f'!!! 終了が違う {a[0]} {b[0]}',f
    if a[2]!=b[2]: return '!!! 診断が違う',f
    if norm(a[1])!=norm(b[1]): return '!!! 中身が違う',f
    for l in b[1].split('\n'):
        if '"definition"' in l:
            j=json.loads(l)
            if j['decided']=='bodies' and not j.get('opened'): return '!!! 理由が無い',f
            if j['decided']=='summaries' and j.get('opened'): return '!!! 理由が余る',f
    return '同じ',f
c=collections.Counter()
with ThreadPoolExecutor(4) as p:
    for r,f in p.map(one,fs):
        c[r]+=1
        if '!!!' in r and c[r]<4: print(r,f)
print(dict(c))
