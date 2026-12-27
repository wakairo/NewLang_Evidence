"""drop.py NEW SOURCES...: remove the assertions and weaken the guards that an accepted
program needs, several at once. Each one alone gives the place that is expected."""
import subprocess,sys,re,random,glob,json,collections,hashlib,os
from concurrent.futures import ThreadPoolExecutor
C=sys.argv[1]; R=random.Random(2584)
def run(t,*f):
    q=subprocess.run([C,'--check',*f,'/dev/stdin'],input=t.encode(),capture_output=True,timeout=300)
    o=q.stderr.decode(errors='replace'); return q.returncode,[(int(l),int(c),k) for l,c,k in re.findall(r'^/dev/stdin:(\d+):(\d+)-\d+:\d+: error\([a-z]+\)\[([^]]+)\]',o,re.M)],o
def faults(t):
    out=[]
    for m in re.finditer(r'assert\([^;\n]*\);',t): out.append((m.start(),m.end(),' '*(m.end()-m.start())))
    for m in re.finditer(r'if \(([^(){}|&\n]*?(?:<=|>=|<|>|!=)[^(){}|&\n]*(?:\([^()]*\))?)\)',t): out.append((m.start(1),m.end(1),'true'.ljust(m.end(1)-m.start(1)) if m.end(1)-m.start(1)>=4 else None))
    return [x for x in out if x[2]]
def put(t,fs):
    for a,b,x in fs: t=t[:a]+x+t[b:]
    return t
def one(t):
    if run(t)[0]: return None
    need=[]
    fs=faults(t); R2=random.Random(len(t)); R2.shuffle(fs)
    for f in fs[:14]:
        r=run(put(t,[f]))
        if r[0]==3 and r[1]: need.append((f,r[1][0]))
    if len(need)<2: return None
    need=need[:6]
    bad=put(t,[f for f,_ in need]); want={p for _,p in need}
    r=run(bad,'--errors=some'); 
    if r[0]!=3: return None
    r5=run(bad,'--errors=some')
    return bad,want,r[1],r5[1],r[2]
T={}
for p in sys.argv[2:]:
    if p.endswith('.jsonl'):
        L=[json.loads(l) for l in open(p)]; L=[d['source'] for d in L if 'source' in d]; R.shuffle(L); L=L[:60]
    else: L=[open(p,errors='replace').read()]
    for t in L:
        if t.isascii() and ('assert' in t or 'if (' in t): T[hashlib.sha1(t.encode()).digest()]=t
T=list(T.values()); R.shuffle(T)
n=collections.Counter(); miss=[];extra=[]
with ThreadPoolExecutor(3) as ex:
    for x in ex.map(one,T[:int(os.environ.get('N','3000'))]):
        if not x: continue
        bad,want,all_,some,o=x; got=set(all_)
        n['programs']+=1; n['places']+=len(want); n['first check today']+=1; n['found']+=len(want&got); n['found by some']+=len(want&set(some))
        n['findings']+=len(got); n['not expected']+=len(got-want)
        n['complete']+=want<=got
        if want-got: miss.append((bad,want-got,o))
        if got-want: extra.append((bad,sorted(got-want),o))
print(dict(n))
json.dump([(b,sorted(w),o) for b,w,o in miss],open('/tmp/w/miss.json','w')); json.dump(extra,open('/tmp/w/extra.json','w'))
