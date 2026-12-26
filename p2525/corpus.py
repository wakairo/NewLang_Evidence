"""corpus.py N A B: verdicts of A and B over 1/N of all fixed and random sets, with CPU time."""
import json,sys,subprocess,random,os,collections,re,resource,time
from concurrent.futures import ThreadPoolExecutor
A='/tmp/t11/archive/cycle11-loops-fields/'; W='/home/user/w/c13/'
P='/tmp/corpus.jsonl'
if not os.path.exists(P):
    out=[]
    for f in [W+'archive/cycle12-loops/shapes-public.jsonl']+[A+x+'-public.jsonl' for x in('places','loops','fields')]:
        for l in open(f):
            z=json.loads(l); s=z['source']; i=s.rindex('fn main'); out+=[('T',z['expected'],s),('Tdef',z['expected'],s[:i]+'fn main() -> unit { unit }\n')]
    sys.path[:0]=[W+'f2528',W+'f2516']
    import bounds
    from multiprocessing import Pool
    with Pool(4) as p:
        for l in p.imap(bounds.pair,range(20000,20800),16): out+=[('bounds','safe' if v is None else 'unsafe',t) for _,t,v in l]
    random.Random(1).shuffle(out); open(P,'w').write('\n'.join(json.dumps(x) for x in out))
Z=[json.loads(l) for l in open(P)][::int(sys.argv[1])]
def run(K,t):
    q=subprocess.run([K,'--check','/dev/stdin'],input=t,capture_output=True,text=True,timeout=60); return 'OK' if not q.returncode else (re.findall(r'\[([A-Z0-9-]+)\]',q.stderr) or ['?%d'%q.returncode])[0]
R=[]
for K in sys.argv[2:]:
    a=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
    with ThreadPoolExecutor(4) as x: r=list(x.map(lambda z:run(K,z[2]),Z))
    R.append(r); c=collections.Counter((z[0],z[1],v=='OK') for z,v in zip(Z,r)); print(K,'cpu %.1f'%(resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime-a),{k:v for k,v in sorted(c.items()) if k[2]},'FALSE',sum(z[1]!='safe' and v=='OK' for z,v in zip(Z,r)))
d=[(z,a,b) for z,a,b in zip(Z,R[0],R[-1]) if (a=='OK')!=(b=='OK')]
print(len(Z),'different',collections.Counter((z[0],z[1],a,b) for z,a,b in d))
json.dump(d,open('/tmp/corpus.diff','w'))
