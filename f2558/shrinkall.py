# 上限だけを変えた複数のコンパイラを、同じ例で元の版と比べる。どちらかだけが受理する例を全部出す。
#   python3 shrinkall.py 元のnewlangc 例の置き場 名前の一部(なしは '') 縮めたnewlangc…
import sys,os,re,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
A,P,W,*K=sys.argv[1:]; F=[f for f in sorted(os.listdir(P)) if f.endswith('.nl') and W in f]
def chk(k,f):
    try: q=subprocess.run([k,'--check',P+'/'+f],capture_output=True,text=True,timeout=120)
    except subprocess.TimeoutExpired: return -99,'TIMEOUT'
    m=re.search(r'\[([\w-]+)\]',q.stderr); return q.returncode,m[1] if m else ''
with ThreadPoolExecutor(4) as ex:
    base=list(ex.map(lambda f:chk(A,f),F)); print('例',len(F),'元が受理',sum(b[0]==0 for b in base),flush=True)
    for k in K:
        r=list(ex.map(lambda f:chk(k,f),F)); more=[(f,b[1]) for f,b,x in zip(F,base,r) if x[0]==0 and b[0]]; less=collections.Counter(x[1] for b,x in zip(base,r) if b[0]==0 and x[0]); bad=[f for f,x in zip(F,r) if x[0]<0]
        lost=[(f,x[1]) for f,b,x in zip(F,base,r) if b[0]==0 and x[0] and x[1]!='PROOF-SEARCH-LIMIT']
        print('!!!' if more or bad else '   ',os.path.basename(k),'増えた受理',len(more),more[:6],'減った受理',sum(less.values()),dict(less.most_common(4)),'異常',bad[:3],flush=True)
