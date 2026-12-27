"""fuzzjson.py NEWLANGC(ASan) COUNT PUBLIC.jsonl...: broken variants of public programs, with bytes
that are no UTF-8. No crash is expected, and every line is JSON between a start and an end."""
import subprocess,sys,random,json,re,collections
from concurrent.futures import ThreadPoolExecutor
C=sys.argv[1]; N=int(sys.argv[2]); R=random.Random(11); S=[]
for p in sys.argv[3:]:
    L=[d['source'] for d in map(json.loads,open(p)) if 'source' in d and len(d['source'])<4000]; S+=R.sample(L,min(60,len(L)))
def mut(s):
    for _ in range(R.randint(1,4)):
        t=re.findall(r'\w+|\s+|[^\w\s]',s) or ['x']; i=R.randrange(len(t)); k=R.random()
        if k<.4: t[i]=R.choice(t)
        elif k<.7: del t[i:i+R.randint(1,3)]
        elif k<.9: t.insert(i,R.choice(t))
        else: t[i]='"é\t\\'
        s=''.join(t)
    b=s.encode()
    if R.random()<.2: i=R.randrange(len(b)+1); b=b[:i]+bytes([R.randrange(256)])+b[i:]
    return b
def one(s):
    q=subprocess.run([C,'--check','--errors=some','--diagnostic-format=json','/dev/stdin'],input=s,capture_output=True,timeout=300)
    try:
        j=[json.loads(l) for l in q.stderr.decode().splitlines()]; ok=j[0]['record']=='start' and j[-1]['record']=='end' and j[-1]['status']==q.returncode and j[-1]['search']!='failure'
    except Exception: j=[]; ok=False
    return s,q,j,ok and q.returncode in(0,3)
n=collections.Counter()
with ThreadPoolExecutor(4) as ex:
    for s,q,j,ok in ex.map(one,[mut(R.choice(S)) for _ in range(N)]):
        n[q.returncode]+=1; n['more']+=sum(x['record']=='refusal' for x in j)>1
        if not ok: n['BAD']+=1; print(q.returncode,q.stderr[-500:]); open('/tmp/crash.nl','wb').write(s)
print(dict(n))
