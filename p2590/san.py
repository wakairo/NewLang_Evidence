import json,random,subprocess,sys,glob
from concurrent.futures import ThreadPoolExecutor as T
exe,n,seed=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
Z=[json.loads(l).get('source') for f in sorted(glob.glob('/tmp/m/sets/*.jsonl')) for l in open(f)]
Z=[z for z in Z if z]; Z=random.Random(seed).sample(Z,n)
Z+=[open(f).read() for f in glob.glob('/tmp/m/up/tests/p2590/*/*.nl')+glob.glob('/tmp/m/new/*.nl')+glob.glob('/tmp/m/c19/bad/**/*.nl',recursive=True)]
def go(s):
    q=subprocess.run([exe,'--check','/dev/stdin'],input=s,capture_output=True,text=True)
    return s if q.returncode not in(0,3,2,4,1) or 'runtime error' in q.stderr or 'Sanitizer' in q.stderr else None
with T(2) as p: B=[x for x in p.map(go,Z) if x]
print(exe,len(Z),'bad',len(B)); print(B[:1])
