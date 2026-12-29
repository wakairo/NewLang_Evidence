import re,random,subprocess,sys,time,collections,os
from concurrent.futures import ThreadPoolExecutor
seed,secs=int(sys.argv[1]),float(sys.argv[2]); rnd=random.Random(seed); D=f'mut{seed}'; os.makedirs(D,exist_ok=True)
B={n:open('adv/'+n).read() for n in sorted(os.listdir('adv'))}
W=None
def mut(s):
    for _ in range(rnd.choice((1,1,2,3))):
        c=rnd.random()
        if c<.2: T=list(re.finditer(r'usize\(\d+\)',s)); f=lambda m:f'usize({rnd.choice((0,1,2,3,5,7,8,9,64))})'
        elif c<.35: T=list(re.finditer(r'<=|>=|==|(?<= )[<>](?= )',s)); f=lambda m:rnd.choice(['<','<=','>','>=','=='])
        elif c<.75:
            T=list(re.finditer(r'(?:let \w+ = [^;{}]*;|(?:store|release_heap|assert|close\w*|end\w*|free\w*)\([^;{}]*\);)',s))
            if len(T)>1:
                m,k=rnd.sample(T,2); s=s[:k.start()]+m[0]+' '+s[k.start():] if rnd.random()<.6 else s[:m.start()]+s[m.end():]
            continue
        else: T=[m for m in re.finditer(r'(?<![\w@.])[a-z_]+\w*(?![\w(:<])',s) if m[0] not in KW]; f=lambda m:rnd.choice(T)[0]
        if T: m=rnd.choice(T); s=s[:m.start()]+f(m)+s[m.end():]
    return s
KW=set('let if else match loop break continue return fn struct sum true false unit read write store assert'.split())
V={'old':'n-a7d6f11a','new':'n-sum'}
def run(c,**k): return subprocess.run(c,capture_output=True,text=True,errors='replace',timeout=20,**k)
def one(a):
    i,s=a; f=f'{D}/{i}.nl'; open(f,'w').write(s); R=[]
    try:
        for v in V.values(): R.append(run([f'/tmp/w/{v}/newlangc','--check',f]).returncode)
    except subprocess.TimeoutExpired: return i,('TO',),None
    bad=None
    if R[1]==0:
        c=f'{D}/{i}.c'; e=run(['/tmp/w/n-sum/newlangc','--emit-c17-to',c,f])
        if e.returncode: bad='emit '+e.stderr[:100]
        else:
            g=run(['gcc-14','-std=c17','-w','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all',c,'-o',c[:-2]])
            if g.returncode: bad='cc '+g.stderr[:200]
            else:
                try: r=run([os.path.abspath(c[:-2])],env={'ASAN_OPTIONS':'allocator_may_return_null=1'}); bad='san '+r.stderr[:300] if 'Sanitizer' in r.stderr or 'runtime error' in r.stderr else ('trap' if r.returncode else None)
                except subprocess.TimeoutExpired: bad='loop'
        for x in(c,c[:-2]):
            if os.path.exists(x): os.remove(x)
    if R[0]==R[1] and not (bad and bad!='trap' and bad!='loop'): os.remove(f)
    return i,tuple(R),bad
C=collections.Counter(); K=collections.Counter(); t=time.time(); i=0
with ThreadPoolExecutor(2) as ex:
    while time.time()-t<secs:
        A=[(i+j,mut(rnd.choice(list(B.values())))) for j in range(60)]; i+=60
        for j,R,b in ex.map(one,A):
            C[R]+=1; K[(b or '-').split()[0]]+=1
            if (b and b.split()[0] in('san','cc','emit')) or (R==(0,3)): print(f'{D}/{j}.nl',R,b)
print(i,dict(C),dict(K))
