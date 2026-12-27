"""fuzz.py NEWLANGC(ASan) COUNT: broken variants of refused programs; no crash is expected.
The sources are the files that drop.py left in /tmp/w, and corpus-a.json of v2585."""
import subprocess,sys,random,json,re,collections
from concurrent.futures import ThreadPoolExecutor
C=sys.argv[1]; N=int(sys.argv[2]); R=random.Random(7)
S=[x[0] for f in('miss','extra') for x in json.load(open(f'/tmp/w/{f}.json'))]+[open('/tmp/t/'+f).read() for f in('a.nl','b.nl','r.nl')]+[s['src'] for r in json.load(open('/tmp/v/v2585/corpus-a.json')) for s in r['snaps']]
S=[s for s in S if len(s)<6000]
def mut(s):
    for _ in range(R.randint(1,4)):
        t=re.findall(r'\w+|\s+|[^\w\s]',s) or ['x']; i=R.randrange(len(t)); k=R.random()
        if k<.4: t[i]=R.choice(t)
        elif k<.7: del t[i:i+R.randint(1,3)]
        elif k<.9: t.insert(i,R.choice(t))
        else: t=t[:i]
        s=''.join(t)
    return s
def one(s):
    q=subprocess.run([C,'--check','--errors=some','/dev/stdin'],input=s.encode(),capture_output=True,timeout=300); return s,q.returncode,q.stderr
n=collections.Counter()
with ThreadPoolExecutor(4) as ex:
    for s,r,e in ex.map(one,[mut(R.choice(S)) for _ in range(N)]):
        n[r]+=1; n['more']+=e.count(b': error(')>1
        if r not in(0,1,3,4) or b'Sanitizer' in e or b'INTERNAL' in e: print(r,e[-600:]); open('/tmp/w/crash.nl','w').write(s); n['BAD']+=1
print(dict(n))
