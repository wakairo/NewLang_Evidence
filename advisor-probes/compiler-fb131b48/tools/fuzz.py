import re,random,subprocess,sys,os,time,collections,glob
from concurrent.futures import ThreadPoolExecutor
N,seed,secs,W=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; names=sys.argv[5].split(','); os.makedirs(W,exist_ok=True)
rnd=random.Random(seed); S={n:open(f'/tmp/w/fz/bases/{n}.nl').read() for n in names}
KW=set('fn let loop if else return break continue match struct sum export c unit true false read store element len span ref write usize u8 u32 u64 i64 i32 m32 bool byte Some None Option HeapArray Array subspan loan_read loan_write array_span release_heap try_heap_array nonnull'.split())
def mut(s):
    for _ in range(rnd.choice((1,1,1,2,2,3))):
        c=rnd.random()
        if c<.3:
            T=[m for m in re.finditer(r'(?:release_heap|store|storage_write_byte|copy_raw_bytes|deallocate|set_a|set_b|copy_elements)\([^;{}]*\);|return [^;{}]*;|break [^;{}]*;|continue\([^;{}]*\);',s)]
            if not T: continue
            m=rnd.choice(T); r=rnd.choice(['',m[0]+' '+m[0],rnd.choice(T)[0]]); s=s[:m.start()]+r+s[m.end():]
        elif c<.65:
            T=[m for m in re.finditer(r'<=|>=|==|!=|(?<= )[<>+*/%-](?= )|(?:usize|u8|u32|u64)\(\d+\)',s)]
            if not T: continue
            m=rnd.choice(T); t=m[0]
            if t[0]=='u': k=t.index('('); r=f'{t[:k]}({max(0,int(t[k+1:-1])+rnd.choice((-1,1,2)))})'
            elif t in'+-*/%': r=rnd.choice('+-*/%')
            else: r=rnd.choice(['<','<=','>','>=','==','!='])
            s=s[:m.start()]+r+s[m.end():]
        else:
            T=[m for m in re.finditer(r'\b[a-z]\w*\b(?![(<{:])',s) if m[0] not in KW]; m=rnd.choice(T)
            near=[t for t in T if abs(t.start()-m.start())<500]; s=s[:m.start()]+rnd.choice(near)[0]+s[m.end():]
    return s
def driver(h,b,i):
    P=re.findall(r'^(\w+) (\w+)\((.*)\);',h,re.M); o=[f'#include "{b}.h"\n#include "/tmp/w/fz/rt.h"\nint main(void){{x={88172645463325252+i}ull;alarm(3);for(int it=0;it<1500;it++){{']
    for _,f,a in P:
        o.append('{'); A=[]; F=[]
        q=a.split(', ')
        for k,p in enumerate(q):
            if p=='void': continue
            m=re.match(r'(const )?(\w+) \*(\w+)$',p)
            if m and k+1<len(q) and q[k+1]==f'size_t {m[3]}_len':
                o.append(f'size_t n{k}=L();{m[2]}*p{k}=__real_malloc(n{k}*sizeof*p{k}+!n{k});for(size_t z=0;z<n{k};z++)p{k}[z]=({m[2]})V();'); A.append(f'n{k}?p{k}:p{k}+0,n{k}'); F.append(k)
            elif m: o.append(f'{m[2]}*p{k}=__real_malloc(sizeof*p{k});*p{k}=0;'); A.append(f'p{k}'); F.append(k)
            elif not p.endswith('_len'): A.append(f'({p.split()[0]})V()')
        o.append(f'fa=(int)(r()%5)-2;ac=0;{f}({",".join(A)});fa=-1;'+''.join(f'free(p{k});' for k in F)+'}')
    return '\n'.join(o)+'}return 0;}\n'
def one(a):
    i,name,s=a; b=f'{W}/m{i}'; open(b+'.nl','w').write(s)
    try: q=subprocess.run([N,'--emit-c-library',b,b+'.nl'],capture_output=True,text=True,timeout=30)
    except subprocess.TimeoutExpired: return 'slow',name,''
    m=re.search(r'error\([a-z]+\)\[([A-Z0-9-]+)\]',q.stderr)
    if q.returncode: os.remove(b+'.nl'); return 'refused' if 0<q.returncode<100 else 'CRASH',name,m[1] if m else q.stderr[:150]
    open(b+'_m.c','w').write(driver(open(b+'.h').read(),b,i))
    g=subprocess.run(['gcc-14','-std=gnu17','-w','-O1','-g','-fsanitize=address,undefined','-fno-sanitize-recover=all','-Wl,--wrap=malloc,--wrap=calloc,--wrap=aligned_alloc',b+'.c',b+'_m.c','-o',b],capture_output=True,text=True)
    if g.returncode: return 'GCC',name,b+' '+g.stderr[:300]
    p=subprocess.run([b],capture_output=True,text=True,errors='replace',env={'ASAN_OPTIONS':'detect_leaks=1'}); os.remove(b); e=p.stderr
    if 'Sanitizer' in e or 'runtime error' in e: return 'BAD',name,f'{b}.nl '+' '.join(re.findall(r'SUMMARY: .*|runtime error.*',e)[:2])
    return ('ok' if p.returncode==0 else 'hang' if p.returncode in(-14,142) else 'trap'),name,''
C=collections.Counter();RC=collections.Counter();PN=collections.Counter()
with ThreadPoolExecutor(2) as ex:
    for r_ in ex.map(one,[(k,n,S[n]) for k,n in enumerate(S)]): print('BASE',r_)
    t0=time.time();i=100;seen=set()
    while time.time()-t0<secs:
        A=[]
        while len(A)<120:
            n=rnd.choice(names); s=mut(S[n])
            if s in seen or s==S[n]: continue
            seen.add(s); A.append((i,n,s)); i+=1
        for r_ in ex.map(one,A):
            C[r_[0]]+=1
            if r_[0]=='refused': RC[r_[2]]+=1
            else: PN[r_[1]]+=1
            if r_[0] in('BAD','GCC','CRASH') and C[r_[0]]<9: print(r_)
print(dict(C),dict(PN)); print(RC.most_common(10))
