"""asan.py NEWLANGC-BUILT-WITH-ASAN [SHARE]: --check of every program of exits, arms, outer (and 3,000 of mix, 250 pairs of changes) with a compiler that watches its own memory. SHARE n takes every n-th. Prints what was reported, by the first place in the compiler, with one program for each."""
import sys,os,re,subprocess,tempfile,pathlib,collections
from concurrent.futures import ThreadPoolExecutor
import exits,arms,outer,mix,changes
def texts():
    for a,s,f in exits.every():
        if a[0]=='ptr': yield 'exits.'+exits.name(a,s,f),lambda a=a,s=s,f=f:exits.make(a,s,f)
    for a,f in arms.every():
        if a[0]=='ptr': yield 'arms.'+arms.name(a,f),lambda a=a,f=f:arms.make(a,f)
    for a,f in outer.every(): yield 'outer.'+outer.name(a,f),lambda a=a,f=f:outer.make(a,f)
    for s in range(50000,53000,2): yield f'mix.{s}',lambda s=s:mix.make(s)
    for n,x,b,a in changes.pairs(): yield 'changes.'+n,lambda a=a:a['unit']
def one(q):
    n,t=q
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as h:
        h.write(t()); h.flush(); p=subprocess.run([C,'--check',h.name],capture_output=True,text=True,env={**os.environ,'ASAN_OPTIONS':'detect_leaks=0','UBSAN_OPTIONS':'print_stacktrace=1'})
    e=p.stderr; m=re.search(r'(ERROR: AddressSanitizer: [\w-]+|runtime error: [^\n]{0,80})',e); w=re.search(r'#\d+ \S+ in (\w+) \S*src/(\S+)',e); return n,(m[1],w and w[1]+' '+w[2]) if m else None,p.returncode
C=os.path.abspath(sys.argv[1]); k=int(sys.argv[2]) if len(sys.argv)>2 else 1; L=list(texts())[::k]; K=collections.defaultdict(list); R=collections.Counter()
for n,b,r in ThreadPoolExecutor(4).map(one,L):
    R[r]+=1
    if b: K[b].append(n)
print('programs',len(L),'exit',dict(R)); [print(len(v),*b,v[:3]) for b,v in sorted(K.items(),key=lambda x:-len(x[1]))]; print('reported',sum(map(len,K.values())))
