# 探索が上限に達した時に受理の側へ倒れる件（#2538）を、4つの版で比べる。
#   python3 limitrun.py main never unk log 組 [開始 終了]
# never：矛盾を一度も見つけない（いちばん傾いた）版。main が断り never が受理する物は「加」と出し、KEEP= の先に残す。
# unk：上限に達したら断る版。main が受理し unk が断る物は「失」。log：上限に達したら @@ を出す版。
import sys,os,subprocess,tempfile,re,collections
from concurrent.futures import ThreadPoolExecutor
import same
K=sys.argv[1:5]; s=sys.argv[5]; a,b=(int(x) for x in (sys.argv[6:8] or (0,0))); keep=os.environ.get('KEEP')
def one(q):
    i,t=q; r=[]
    with tempfile.TemporaryDirectory() as d:
        open(d+'/i.nl','w').write(t)
        for k in K:
            try: p=subprocess.run([k,'--check','i.nl'],cwd=d,capture_output=True,text=True,timeout=120); r.append((p.returncode,p.stderr))
            except subprocess.TimeoutExpired: r.append((99,''))
    return i,t,r
def mk(e): m=re.search(r'\[([A-Z0-9-]+)\]',e); return m and m[1]
L=same.items(s,a,b); c=collections.Counter()
with ThreadPoolExecutor(4) as e:
    for i,t,(m,n,u,l) in e.map(one,L):
        c['計']+=1; c['受理']+=m[0]==0; hit=collections.Counter(re.findall('@@(\\w+)',l[1]))
        if hit: c['上限']+=1; c['上限で受理']+=m[0]==0
        if m[0]!=n[0] or (m[0] and mk(m[1])!=mk(n[1])):
            w='加' if m[0] and not n[0] else '失never' if n[0] and not m[0] else '診'; c[w]+=1; print(w,i,mk(m[1]),mk(n[1]))
            if keep and w=='加': os.makedirs(keep,exist_ok=True); open(f'{keep}/{s}-{str(i).replace("/","_")}.nl','w').write(t)
        if m!=u: c['失' if not m[0] and u[0] else 'unk診']+=1; print('unk',i,m[0],mk(m[1]),u[0],mk(u[1]))
        if hit: print('上限',i,m[0],mk(m[1]),dict(hit))
print('==',s,a,b,dict(c))
