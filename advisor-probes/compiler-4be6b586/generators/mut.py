# mutation search for false accepts: change accepted programs, run whatever is still accepted under sanitizers
import sys,os,glob,random,re,subprocess,tempfile,time,collections,hashlib,runpy
from concurrent.futures import ThreadPoolExecutor
N,SEED,SECS=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); OUT=sys.argv[4]
src=[open(f).read() for p in sys.argv[5:] for f in sorted(glob.glob(p+'/**/*.nl',recursive=True)) if '_ok' in f or 'p2507' in f]
src=[s for s in src if 'HeapArray' in s or 'try_heap' in s]
rnd=random.Random(SEED); os.makedirs(OUT,exist_ok=True)
def mut(s):
    for _ in range(rnd.choice([1,1,2,3])):
        k=rnd.randrange(9)
        def sub(rx,f):
            ms=list(re.finditer(rx,s))
            if not ms: return s
            m=rnd.choice(ms); return s[:m.start()]+f(m)+s[m.end():]
        if k==0: s=sub(r'[^;{}|]+;',lambda m:'')                       # drop a statement
        elif k==1: s=sub(r'<=|>=|==|!=| < | > ',lambda m:rnd.choice(['<=','>=','==','!=',' < ',' > ']))
        elif k==2: s=sub(r'usize\(\d+\)',lambda m:f'usize({rnd.choice([0,1,2,3,5,9])})')
        elif k==3:
            ids=re.findall(r'\blet (\w+) =|(\w+): (?:usize|HeapArray<u8>|span<\w+,u8>)',s); ids=[a or b for a,b in ids]
            if ids: s=sub(r'\b(?:'+'|'.join(set(ids))+r')\b',lambda m:rnd.choice(ids))
        elif k==4: s=sub(r' \+ | - ',lambda m:rnd.choice([' + ',' - ']))
        elif k==5: s=sub(r'release_heap\(\w+\)',lambda m:rnd.choice(['unit',m.group(0)+'; '+m.group(0)]))
        elif k==6:                                                      # duplicate / move a statement
            ms=list(re.finditer(r'(?<=[;{}])[^;{}|]+;',s))
            if len(ms)>1: a,b=rnd.sample(ms,2); s=s[:b.start()]+a.group(0)+s[b.start():]
        elif k==7: s=sub(r'if \(([^(){}]+)\) \{',lambda m:rnd.choice(['if (true) {','if (false) {']))
        else: s=sub(r'(continue|break|return)\b[^;]*;',lambda m:rnd.choice(['return unit;','break unit;',m.group(0)]))
    return s
C=collections.Counter(); seen=set(); hits=[]
def one(s):
    with tempfile.TemporaryDirectory() as d:
        f=d+'/a.nl'; open(f,'w').write(s)
        try: r=subprocess.run([N,'--emit-c17-to',d+'/a.c',f],capture_output=True,text=True,timeout=20)
        except subprocess.TimeoutExpired: return 'compiler-timeout',s,''
        if r.returncode<0: return 'compiler-crash',s,str(r.returncode)
        if r.returncode:
            if 'error(internal)' in r.stderr: return 'internal',s,r.stderr[:300]
            if 'BACKEND' in r.stderr: return 'c17stop',s,r.stderr[:200]
            return 'refused',s,''
        g=subprocess.run(['gcc-14','-w','-std=c17','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all',d+'/a.c','-o',d+'/a'],capture_output=True,text=True)
        if g.returncode: return 'cc-fail',s,g.stderr[:300]
        try: x=subprocess.run([d+'/a'],capture_output=True,text=True,timeout=5)
        except subprocess.TimeoutExpired: return 'run-timeout',s,''
        if 'Sanitizer' in x.stderr or 'runtime error' in x.stderr: return 'UNSAFE',s,x.stderr[:600]
        return ('ran' if x.returncode==0 else 'trap'),s,''
end=time.time()+SECS
with ThreadPoolExecutor(4) as e:
    while time.time()<end:
        batch=[]
        while len(batch)<200:
            m=mut(rnd.choice(src)); h=hash(m)
            if h not in seen: seen.add(h); batch.append(m)
        for t,s,x in e.map(one,batch):
            C[t]+=1
            if t not in('refused','ran','trap','run-timeout'):
                open(f'{OUT}/{t}-{C[t]}.nl','w').write(s+'\n// '+x.replace('\n','\n// '))
print(len(src),'sources',dict(C))
